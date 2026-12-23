
import json
from pathlib import Path


GOLDEN_DIR = Path(__file__).resolve().parents[2] / "tests" / "golden_set"


def normalize_skill(skill):
    return " ".join(skill.lower().strip().split())


def calculate_metrics(expected, predicted):
    expected_set = {normalize_skill(s) for s in expected}
    predicted_set = {normalize_skill(s) for s in predicted}

    true_positive = len(expected_set & predicted_set)
    false_positive = len(predicted_set - expected_set)
    false_negative = len(expected_set - predicted_set)

    precision = (
        true_positive / (true_positive + false_positive)
        if true_positive + false_positive else 0
    )

    recall = (
        true_positive / (true_positive + false_negative)
        if true_positive + false_negative else 0
    )

    f1 = (
        2 * precision * recall / (precision + recall)
        if precision + recall else 0
    )

    return {
        "true_positive": true_positive,
        "false_positive": false_positive,
        "false_negative": false_negative,
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1_score": round(f1, 4)
    }


def load_golden_set():
    records = []

    for path in sorted(GOLDEN_DIR.glob("resume_*.json")):
        with open(path, "r", encoding="utf-8") as file:
            records.append(json.load(file))

    return records


def evaluate_predictions(predictions):
    records = load_golden_set()

    if len(predictions) != len(records):
        raise ValueError("Prediction count must match golden dataset count.")

    total_tp = 0
    total_fp = 0
    total_fn = 0
    resume_results = []

    for record, predicted in zip(records, predictions):
        metrics = calculate_metrics(
            record["expected_skills"],
            predicted
        )

        total_tp += metrics["true_positive"]
        total_fp += metrics["false_positive"]
        total_fn += metrics["false_negative"]

        resume_results.append({
            "resume_id": record["resume_id"],
            "metrics": metrics
        })

    precision = total_tp / (total_tp + total_fp) if total_tp + total_fp else 0
    recall = total_tp / (total_tp + total_fn) if total_tp + total_fn else 0

    f1 = (
        2 * precision * recall / (precision + recall)
        if precision + recall else 0
    )

    return {
        "total_resumes": len(records),
        "total_true_positive": total_tp,
        "total_false_positive": total_fp,
        "total_false_negative": total_fn,
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1_score": round(f1, 4),
        "resume_results": resume_results
    }
