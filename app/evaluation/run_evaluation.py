
import json
import os
import time
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

from app.evaluation.evaluator import (
    load_golden_set,
    calculate_metrics,
)

from app.evaluation.prompts import (
    BASELINE_PROMPT,
    IMPROVED_PROMPT,
)


# ==================================================
# CONFIGURATION
# ==================================================

load_dotenv()

MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.5-flash-lite"
).strip()

API_KEY = os.getenv("GEMINI_API_KEY")

OUTPUT_DIR = Path("outputs")

REQUEST_INTERVAL_SECONDS = 8
MAX_RETRIES = 5
RETRY_WAIT_SECONDS = 15

_last_request_time = 0.0


# ==================================================
# REQUEST PACING
# ==================================================

def wait_for_request_slot():
    """
    Space Gemini API requests to reduce rate-limit errors.
    """

    global _last_request_time

    elapsed = time.monotonic() - _last_request_time

    remaining = REQUEST_INTERVAL_SECONDS - elapsed

    if remaining > 0:
        print(
            f"Waiting {remaining:.1f} seconds "
            "before next Gemini request..."
        )

        time.sleep(remaining)

    _last_request_time = time.monotonic()


# ==================================================
# RETRYABLE ERROR DETECTION
# ==================================================

def is_retryable_error(error):
    """
    Detect temporary Gemini API errors.
    """

    error_text = str(error).lower()

    retryable_codes = (
        "429",
        "500",
        "502",
        "503",
        "504",
    )

    retryable_messages = (
        "resource_exhausted",
        "rate limit",
        "quota exceeded",
        "unavailable",
        "internal error",
        "deadline exceeded",
        "temporarily unavailable",
        "high demand",
    )

    return (
        any(
            code in error_text
            for code in retryable_codes
        )
        or any(
            message in error_text
            for message in retryable_messages
        )
    )


# ==================================================
# PROMPT PREPARATION
# ==================================================

def prepare_prompt(prompt, resume_text):
    """
    Insert resume text into the prompt.

    Supports prompts with and without the
    {resume_text} placeholder.
    """

    if "{resume_text}" in prompt:

        return prompt.replace(
            "{resume_text}",
            resume_text
        )

    return (
        prompt.strip()
        + "\n\nRESUME:\n"
        + resume_text
    )


# ==================================================
# GEMINI SKILL EXTRACTION
# ==================================================

def extract_skills(client, resume_text, prompt):
    """
    Extract skills from a resume using Gemini.

    Includes request pacing, JSON validation
    and retries for temporary API failures.
    """

    if not isinstance(resume_text, str):
        raise ValueError(
            "Resume text must be a string."
        )

    if not resume_text.strip():
        raise ValueError(
            "Resume text cannot be empty."
        )

    final_prompt = prepare_prompt(
        prompt,
        resume_text
    )

    for attempt in range(1, MAX_RETRIES + 1):

        try:

            wait_for_request_slot()

            print(
                f"Gemini request attempt "
                f"{attempt}/{MAX_RETRIES}"
            )

            response = client.models.generate_content(
                model=MODEL,
                contents=final_prompt,
                config=types.GenerateContentConfig(
                    temperature=0,
                    response_mime_type="application/json",
                ),
            )

            if not response.text:

                raise ValueError(
                    "Gemini returned an empty response."
                )

            result = json.loads(response.text)

            if not isinstance(result, dict):

                raise ValueError(
                    "Gemini response must be a JSON object."
                )

            skills = result.get("skills")

            if not isinstance(skills, list):

                raise ValueError(
                    "Gemini response must contain a skills list."
                )

            if not all(
                isinstance(skill, str)
                for skill in skills
            ):

                raise ValueError(
                    "Every extracted skill must be a string."
                )

            # Remove blank and duplicate skills.
            cleaned_skills = []
            seen = set()

            for skill in skills:

                skill = skill.strip()

                if not skill:
                    continue

                normalized = skill.lower()

                if normalized not in seen:

                    cleaned_skills.append(skill)
                    seen.add(normalized)

            return cleaned_skills

        except Exception as error:

            # Do not retry non-temporary errors.
            if not is_retryable_error(error):
                raise

            if attempt == MAX_RETRIES:

                raise RuntimeError(
                    "Gemini API failed after "
                    f"{MAX_RETRIES} attempts. "
                    f"Last error: {error}"
                ) from error

            wait_time = (
                RETRY_WAIT_SECONDS
                * (2 ** (attempt - 1))
            )

            print(
                f"\nTemporary Gemini API error: {error}"
            )

            print(
                f"Retrying in {wait_time} seconds "
                f"(attempt {attempt + 1}/{MAX_RETRIES})..."
            )

            time.sleep(wait_time)


# ==================================================
# OVERALL EVALUATION METRICS
# ==================================================

def calculate_overall_metrics(resume_results):
    """
    Calculate micro-averaged precision, recall and F1.
    """

    total_tp = sum(
        item["metrics"]["true_positive"]
        for item in resume_results
    )

    total_fp = sum(
        item["metrics"]["false_positive"]
        for item in resume_results
    )

    total_fn = sum(
        item["metrics"]["false_negative"]
        for item in resume_results
    )

    precision = (
        total_tp / (total_tp + total_fp)
        if total_tp + total_fp
        else 0
    )

    recall = (
        total_tp / (total_tp + total_fn)
        if total_tp + total_fn
        else 0
    )

    f1 = (
        2 * precision * recall / (precision + recall)
        if precision + recall
        else 0
    )

    return {
        "total_true_positive": total_tp,
        "total_false_positive": total_fp,
        "total_false_negative": total_fn,
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1_score": round(f1, 4),
    }


# ==================================================
# EVALUATE ONE PROMPT
# ==================================================

def evaluate_prompt(client, records, prompt):
    """
    Run Gemini extraction on all golden resumes
    and compare predictions against expected skills.
    """

    resume_results = []

    for index, record in enumerate(records, start=1):

        resume_id = record["resume_id"]

        print(
            f"\nProcessing {resume_id} "
            f"({index}/{len(records)})"
        )

        predicted = extract_skills(
            client,
            record["resume_text"],
            prompt,
        )

        expected = record["expected_skills"]

        metrics = calculate_metrics(
            expected,
            predicted,
        )

        resume_results.append({
            "resume_id": resume_id,
            "expected_skills": expected,
            "predicted_skills": predicted,
            "metrics": metrics,
        })

        print(
            f"Precision: {metrics['precision']}"
        )

        print(
            f"Recall: {metrics['recall']}"
        )

        print(
            f"F1: {metrics['f1_score']}"
        )

    overall = calculate_overall_metrics(
        resume_results
    )

    return {
        "total_resumes": len(records),
        **overall,
        "resume_results": resume_results,
    }


# ==================================================
# SCORE STABILITY
# ==================================================

def calculate_score_difference(run1, run2):
    """
    Calculate average absolute F1 difference
    between two evaluation runs.
    """

    if len(run1) != len(run2):

        raise ValueError(
            "Both runs must contain the same resumes."
        )

    if not run1:
        return 0

    differences = [
        abs(first - second)
        for first, second in zip(run1, run2)
    ]

    return round(
        sum(differences) / len(differences),
        4,
    )


# ==================================================
# SAVE JSON REPORT
# ==================================================

def save_report(filename, report):
    """
    Save evaluation report as a JSON file.
    """

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    output_path = OUTPUT_DIR / filename

    with open(
        output_path,
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(
            report,
            file,
            indent=4,
            ensure_ascii=False,
        )

    print(
        f"\nSaved: {output_path}"
    )


# ==================================================
# DISPLAY METRICS
# ==================================================

def print_metrics(title, report):
    """
    Display evaluation metrics.
    """

    print("\n" + "=" * 50)
    print(title)
    print("=" * 50)

    print(
        "Precision:",
        report["precision"],
    )

    print(
        "Recall:",
        report["recall"],
    )

    print(
        "F1 Score:",
        report["f1_score"],
    )


# ==================================================
# MAIN EVALUATION PIPELINE
# ==================================================

def main():
    """
    Execute baseline, improved prompt and
    repeated improved-prompt evaluation.
    """

    if not API_KEY:

        raise ValueError(
            "GEMINI_API_KEY is missing from .env"
        )

    records = load_golden_set()

    if len(records) != 8:

        raise ValueError(
            f"Expected 8 golden resumes, "
            f"but found {len(records)}."
        )

    # Validate the golden dataset.
    for record in records:

        if not record.get("resume_text"):

            raise ValueError(
                f"Missing resume_text in "
                f"{record.get('resume_id', 'unknown resume')}."
            )

        if not isinstance(
            record.get("expected_skills"),
            list,
        ):

            raise ValueError(
                f"Invalid expected_skills in "
                f"{record['resume_id']}."
            )

    print(f"Model: {MODEL}")
    print(f"Golden resumes: {len(records)}")

    client = genai.Client(
        api_key=API_KEY
    )

    # ----------------------------------------------
    # RUN 1: BASELINE PROMPT
    # ----------------------------------------------

    print("\nRunning baseline prompt...")

    before_report = evaluate_prompt(
        client,
        records,
        BASELINE_PROMPT,
    )

    # ----------------------------------------------
    # RUN 2: IMPROVED PROMPT
    # ----------------------------------------------

    print("\nRunning improved prompt...")

    after_report = evaluate_prompt(
        client,
        records,
        IMPROVED_PROMPT,
    )

    # ----------------------------------------------
    # RUN 3: IMPROVED PROMPT AGAIN
    # ----------------------------------------------

    print(
        "\nRunning improved prompt a second time..."
    )

    second_run = evaluate_prompt(
        client,
        records,
        IMPROVED_PROMPT,
    )

    # ----------------------------------------------
    # COMPARE TWO IMPROVED-PROMPT RUNS
    # ----------------------------------------------

    run1_f1 = [
        item["metrics"]["f1_score"]
        for item in after_report["resume_results"]
    ]

    run2_f1 = [
        item["metrics"]["f1_score"]
        for item in second_run["resume_results"]
    ]

    average_difference = calculate_score_difference(
        run1_f1,
        run2_f1,
    )

    score_stability = {
        "run_1_f1_scores": run1_f1,
        "run_2_f1_scores": run2_f1,
        "average_f1_difference": average_difference,
    }

    # ----------------------------------------------
    # FINAL REPORT
    # ----------------------------------------------

    final_report = {
        "model": MODEL,
        "temperature": 0,
        "evaluation_type": "Actual Gemini API extraction",
        "golden_dataset_size": len(records),

        "before_prompt_improvement": before_report,

        "after_prompt_improvement": after_report,

        "second_improved_prompt_run": second_run,

        "score_stability": score_stability,
    }

    # ----------------------------------------------
    # SAVE REPORTS
    # ----------------------------------------------

    save_report(
        "evaluation_before.json",
        before_report,
    )

    save_report(
        "evaluation_after.json",
        final_report,
    )

    # ----------------------------------------------
    # DISPLAY FINAL RESULTS
    # ----------------------------------------------

    print_metrics(
        "BEFORE PROMPT IMPROVEMENT",
        before_report,
    )

    print_metrics(
        "AFTER PROMPT IMPROVEMENT",
        after_report,
    )

    print_metrics(
        "SECOND IMPROVED PROMPT RUN",
        second_run,
    )

    print(
        "\nAverage F1 difference between "
        "two improved-prompt runs:",
        average_difference,
    )

    print(
        "\nEvaluation completed successfully."
    )

    return final_report


# ==================================================
# ENTRY POINT
# ==================================================

if __name__ == "__main__":
    main()
