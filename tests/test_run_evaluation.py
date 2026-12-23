
import json
import pytest

from app.evaluation import run_evaluation


def test_calculate_score_difference():
    run1 = [85, 78, 91, 82]
    run2 = [86, 80, 90, 83]

    result = run_evaluation.calculate_score_difference(
        run1, run2
    )

    assert result == 1.25


def test_calculate_score_difference_empty_lists():
    result = run_evaluation.calculate_score_difference(
        [], []
    )

    assert result == 0


def test_calculate_score_difference_mismatched_lengths():
    with pytest.raises(ValueError):
        run_evaluation.calculate_score_difference(
            [85, 90],
            [86]
        )


def test_save_report_creates_json_file(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    report = {
        "precision": 0.93,
        "recall": 0.89
    }

    run_evaluation.save_report(
        "test_report.json",
        report
    )

    output_file = tmp_path / "outputs" / "test_report.json"

    assert output_file.exists()

    with open(output_file, "r", encoding="utf-8") as file:
        saved_data = json.load(file)

    assert saved_data == report



def test_main_runs_complete_evaluation(tmp_path, monkeypatch):
    """
    Test the complete evaluation pipeline without
    making real Gemini API requests.
    """

    monkeypatch.chdir(tmp_path)

    from app.evaluation import run_evaluation

    # Provide 8 valid mock golden resumes.
    records = [
        {
            "resume_id": f"resume_{i:02d}",
            "resume_text": (
                "Python developer with Python and SQL experience."
            ),
            "expected_skills": ["Python", "SQL"],
        }
        for i in range(1, 9)
    ]

    # Mock evaluation report.
    def create_mock_report():
        return {
            "total_resumes": 8,
            "total_true_positive": 16,
            "total_false_positive": 0,
            "total_false_negative": 0,
            "precision": 1.0,
            "recall": 1.0,
            "f1_score": 1.0,
            "resume_results": [
                {
                    "resume_id": record["resume_id"],
                    "expected_skills": ["Python", "SQL"],
                    "predicted_skills": ["Python", "SQL"],
                    "metrics": {
                        "true_positive": 2,
                        "false_positive": 0,
                        "false_negative": 0,
                        "precision": 1.0,
                        "recall": 1.0,
                        "f1_score": 1.0,
                    },
                }
                for record in records
            ],
        }

    # Mock environment and external dependencies.
    monkeypatch.setattr(
        run_evaluation,
        "API_KEY",
        "test-api-key",
    )

    monkeypatch.setattr(
        run_evaluation,
        "load_golden_set",
        lambda: records,
    )

    monkeypatch.setattr(
        run_evaluation.genai,
        "Client",
        lambda api_key: object(),
    )

    monkeypatch.setattr(
        run_evaluation,
        "evaluate_prompt",
        lambda client, records, prompt: create_mock_report(),
    )

    # Run the pipeline.
    result = run_evaluation.main()

    # Verify the result.
    assert result["model"] == run_evaluation.MODEL

    assert result["golden_dataset_size"] == 8

    assert (
        result["before_prompt_improvement"]["f1_score"]
        == 1.0
    )

    assert (
        result["after_prompt_improvement"]["f1_score"]
        == 1.0
    )

    assert (
        result["score_stability"]["average_f1_difference"]
        == 0.0
    )

    # Verify generated JSON reports.
    from pathlib import Path

    assert Path(
        "outputs/evaluation_before.json"
    ).exists()

    assert Path(
        "outputs/evaluation_after.json"
    ).exists()

from types import SimpleNamespace


# --------------------------------------------------
# REQUEST PACING TESTS
# --------------------------------------------------

def test_wait_for_request_slot_sleeps_when_needed(monkeypatch):
    times = iter([104.0, 108.0])
    sleep_calls = []

    monkeypatch.setattr(run_evaluation.time, "monotonic", lambda: next(times))
    monkeypatch.setattr(run_evaluation.time, "sleep", sleep_calls.append)
    monkeypatch.setattr(run_evaluation, "_last_request_time", 100.0)
    monkeypatch.setattr(run_evaluation, "REQUEST_INTERVAL_SECONDS", 8)

    run_evaluation.wait_for_request_slot()

    assert sleep_calls == [4.0]
    assert run_evaluation._last_request_time == 108.0


def test_wait_for_request_slot_does_not_sleep_when_interval_passed(monkeypatch):
    times = iter([110.0, 110.0])
    sleep_calls = []

    monkeypatch.setattr(run_evaluation.time, "monotonic", lambda: next(times))
    monkeypatch.setattr(run_evaluation.time, "sleep", sleep_calls.append)
    monkeypatch.setattr(run_evaluation, "_last_request_time", 100.0)
    monkeypatch.setattr(run_evaluation, "REQUEST_INTERVAL_SECONDS", 8)

    run_evaluation.wait_for_request_slot()

    assert sleep_calls == []
    assert run_evaluation._last_request_time == 110.0


# --------------------------------------------------
# RETRYABLE ERROR TESTS
# --------------------------------------------------

@pytest.mark.parametrize(
    "message",
    [
        "429 RESOURCE_EXHAUSTED",
        "500 internal error",
        "502 bad gateway",
        "503 service unavailable",
        "504 deadline exceeded",
        "rate limit reached",
        "quota exceeded",
        "high demand",
        "temporarily unavailable",
    ],
)
def test_is_retryable_error_returns_true(message):
    assert run_evaluation.is_retryable_error(RuntimeError(message)) is True


@pytest.mark.parametrize(
    "message",
    [
        "invalid API key",
        "permission denied",
        "invalid JSON",
        "bad request",
    ],
)
def test_is_retryable_error_returns_false(message):
    assert run_evaluation.is_retryable_error(RuntimeError(message)) is False


# --------------------------------------------------
# PROMPT PREPARATION TESTS
# --------------------------------------------------

def test_prepare_prompt_replaces_resume_placeholder():
    result = run_evaluation.prepare_prompt(
        "Extract skills from this resume: {resume_text}",
        "Python developer with SQL experience",
    )

    assert result == (
        "Extract skills from this resume: "
        "Python developer with SQL experience"
    )
    assert "{resume_text}" not in result


def test_prepare_prompt_appends_resume_when_placeholder_missing():
    result = run_evaluation.prepare_prompt(
        "Extract technical skills.",
        "Python and SQL developer",
    )

    assert result.startswith("Extract technical skills.")
    assert "RESUME:" in result
    assert "Python and SQL developer" in result


def test_prepare_prompt_strips_prompt_before_appending_resume():
    result = run_evaluation.prepare_prompt(
        "  Extract skills.  ",
        "Python",
    )

    assert result.startswith("Extract skills.\n\nRESUME:")


# --------------------------------------------------
# GEMINI EXTRACTION TESTS
# --------------------------------------------------

def make_mock_client(response_text=None, side_effect=None):
    class MockModels:
        def generate_content(self, **kwargs):
            if side_effect:
                result = side_effect()
                if isinstance(result, Exception):
                    raise result
                return result

            return SimpleNamespace(text=response_text)

    return SimpleNamespace(models=MockModels())


def test_extract_skills_success_and_deduplicates(monkeypatch):
    monkeypatch.setattr(run_evaluation, "wait_for_request_slot", lambda: None)

    client = make_mock_client(
        response_text='{"skills": ["Python", " SQL ", "python", "", "SQL"]}'
    )

    result = run_evaluation.extract_skills(
        client,
        "Python and SQL developer",
        "Extract skills: {resume_text}",
    )

    assert result == ["Python", "SQL"]


@pytest.mark.parametrize(
    "resume_text",
    [
        "",
        "   ",
    ],
)
def test_extract_skills_rejects_empty_resume(resume_text):
    with pytest.raises(ValueError, match="cannot be empty"):
        run_evaluation.extract_skills(
            make_mock_client(response_text='{"skills": ["Python"]}'),
            resume_text,
            "Extract skills: {resume_text}",
        )


def test_extract_skills_rejects_non_string_resume():
    with pytest.raises(ValueError, match="must be a string"):
        run_evaluation.extract_skills(
            make_mock_client(response_text='{"skills": ["Python"]}'),
            None,
            "Extract skills: {resume_text}",
        )


@pytest.mark.parametrize(
    "response_text",
    [
        None,
        "",
        "not valid json",
        '["Python", "SQL"]',
        '{"skills": "Python"}',
        '{"skills": ["Python", 123]}',
    ],
)
def test_extract_skills_rejects_invalid_gemini_responses(
    monkeypatch, response_text
):
    monkeypatch.setattr(run_evaluation, "wait_for_request_slot", lambda: None)

    client = make_mock_client(response_text=response_text)

    with pytest.raises(ValueError):
        run_evaluation.extract_skills(
            client,
            "Python developer",
            "Extract skills: {resume_text}",
        )


def test_extract_skills_retries_temporary_error_then_succeeds(monkeypatch):
    monkeypatch.setattr(run_evaluation, "wait_for_request_slot", lambda: None)
    monkeypatch.setattr(run_evaluation.time, "sleep", lambda seconds: None)
    monkeypatch.setattr(run_evaluation, "MAX_RETRIES", 3)

    calls = {"count": 0}

    def generate_response():
        calls["count"] += 1

        if calls["count"] == 1:
            raise RuntimeError("503 service unavailable")

        return SimpleNamespace(text='{"skills": ["Python", "SQL"]}')

    client = make_mock_client(side_effect=generate_response)

    result = run_evaluation.extract_skills(
        client,
        "Python SQL developer",
        "Extract skills: {resume_text}",
    )

    assert result == ["Python", "SQL"]
    assert calls["count"] == 2


def test_extract_skills_raises_after_retry_limit(monkeypatch):
    monkeypatch.setattr(run_evaluation, "wait_for_request_slot", lambda: None)
    monkeypatch.setattr(run_evaluation.time, "sleep", lambda seconds: None)
    monkeypatch.setattr(run_evaluation, "MAX_RETRIES", 2)

    def always_fail():
        raise RuntimeError("503 service unavailable")

    client = make_mock_client(side_effect=always_fail)

    with pytest.raises(RuntimeError, match="failed after 2 attempts"):
        run_evaluation.extract_skills(
            client,
            "Python developer",
            "Extract skills: {resume_text}",
        )


def test_extract_skills_does_not_retry_non_temporary_error(monkeypatch):
    monkeypatch.setattr(run_evaluation, "wait_for_request_slot", lambda: None)
    monkeypatch.setattr(run_evaluation.time, "sleep", lambda seconds: None)

    def fail():
        raise RuntimeError("invalid API key")

    client = make_mock_client(side_effect=fail)

    with pytest.raises(RuntimeError, match="invalid API key"):
        run_evaluation.extract_skills(
            client,
            "Python developer",
            "Extract skills: {resume_text}",
        )


# --------------------------------------------------
# OVERALL METRICS TESTS
# --------------------------------------------------

def test_calculate_overall_metrics_with_results():
    results = [
        {
            "metrics": {
                "true_positive": 4,
                "false_positive": 1,
                "false_negative": 2,
            }
        },
        {
            "metrics": {
                "true_positive": 3,
                "false_positive": 1,
                "false_negative": 1,
            }
        },
    ]

    report = run_evaluation.calculate_overall_metrics(results)

    assert report["total_true_positive"] == 7
    assert report["total_false_positive"] == 2
    assert report["total_false_negative"] == 3
    assert report["precision"] == 0.7778
    assert report["recall"] == 0.7
    assert report["f1_score"] == 0.7368


def test_calculate_overall_metrics_with_empty_results():
    report = run_evaluation.calculate_overall_metrics([])

    assert report["total_true_positive"] == 0
    assert report["total_false_positive"] == 0
    assert report["total_false_negative"] == 0
    assert report["precision"] == 0
    assert report["recall"] == 0
    assert report["f1_score"] == 0


def test_calculate_overall_metrics_with_zero_denominators():
    results = [
        {
            "metrics": {
                "true_positive": 0,
                "false_positive": 0,
                "false_negative": 0,
            }
        }
    ]

    report = run_evaluation.calculate_overall_metrics(results)

    assert report["precision"] == 0
    assert report["recall"] == 0
    assert report["f1_score"] == 0


# --------------------------------------------------
# SINGLE-PROMPT EVALUATION TESTS
# --------------------------------------------------

def test_evaluate_prompt_processes_all_records(monkeypatch):
    records = [
        {
            "resume_id": "resume_01",
            "resume_text": "Python SQL developer",
            "expected_skills": ["Python", "SQL"],
        },
        {
            "resume_id": "resume_02",
            "resume_text": "Java developer",
            "expected_skills": ["Java"],
        },
    ]

    predictions = iter([
        ["Python", "SQL"],
        ["Java"],
    ])

    monkeypatch.setattr(
        run_evaluation,
        "extract_skills",
        lambda client, resume_text, prompt: next(predictions),
    )

    report = run_evaluation.evaluate_prompt(
        object(),
        records,
        "Test prompt",
    )

    assert report["total_resumes"] == 2
    assert report["precision"] == 1.0
    assert report["recall"] == 1.0
    assert report["f1_score"] == 1.0
    assert len(report["resume_results"]) == 2


def test_evaluate_prompt_with_empty_records():
    report = run_evaluation.evaluate_prompt(
        object(),
        [],
        "Test prompt",
    )

    assert report["total_resumes"] == 0
    assert report["precision"] == 0
    assert report["recall"] == 0
    assert report["f1_score"] == 0
    assert report["resume_results"] == []


# --------------------------------------------------
# DISPLAY METRICS TEST
# --------------------------------------------------

def test_print_metrics_displays_report(capsys):
    report = {
        "precision": 0.95,
        "recall": 0.90,
        "f1_score": 0.92,
    }

    run_evaluation.print_metrics("TEST RESULTS", report)

    output = capsys.readouterr().out

    assert "TEST RESULTS" in output
    assert "Precision:" in output
    assert "Recall:" in output
    assert "F1 Score:" in output
    assert "0.95" in output
    assert "Recall: 0.9" in output
    assert "0.92" in output


# --------------------------------------------------
# MAIN PIPELINE VALIDATION TESTS
# --------------------------------------------------

def test_main_rejects_missing_api_key(monkeypatch):
    monkeypatch.setattr(run_evaluation, "API_KEY", None)

    with pytest.raises(ValueError, match="GEMINI_API_KEY is missing"):
        run_evaluation.main()


def test_main_rejects_wrong_golden_dataset_size(monkeypatch):
    monkeypatch.setattr(run_evaluation, "API_KEY", "test-key")
    monkeypatch.setattr(run_evaluation, "load_golden_set", lambda: [])

    with pytest.raises(ValueError, match="Expected 8 golden resumes"):
        run_evaluation.main()


def test_main_rejects_missing_resume_text(monkeypatch):
    records = [
        {
            "resume_id": f"resume_{i:02d}",
            "resume_text": "Python developer",
            "expected_skills": ["Python"],
        }
        for i in range(1, 9)
    ]
    records[0]["resume_text"] = ""

    monkeypatch.setattr(run_evaluation, "API_KEY", "test-key")
    monkeypatch.setattr(run_evaluation, "load_golden_set", lambda: records)

    with pytest.raises(ValueError, match="Missing resume_text"):
        run_evaluation.main()


def test_main_rejects_invalid_expected_skills(monkeypatch):
    records = [
        {
            "resume_id": f"resume_{i:02d}",
            "resume_text": "Python developer",
            "expected_skills": ["Python"],
        }
        for i in range(1, 9)
    ]
    records[0]["expected_skills"] = "Python"

    monkeypatch.setattr(run_evaluation, "API_KEY", "test-key")
    monkeypatch.setattr(run_evaluation, "load_golden_set", lambda: records)

    with pytest.raises(ValueError, match="Invalid expected_skills"):
        run_evaluation.main()
