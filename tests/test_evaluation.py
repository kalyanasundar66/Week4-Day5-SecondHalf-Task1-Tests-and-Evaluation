
import pytest

import app.evaluation.evaluator as evaluator

from app.evaluation.evaluator import (
    normalize_skill,
    calculate_metrics,
    load_golden_set,
    evaluate_predictions
)


# --------------------------------------------------
# 1. Golden Dataset Tests
# --------------------------------------------------

def test_golden_dataset_contains_eight_resumes():
    records = load_golden_set()

    assert len(records) == 8


def test_golden_resumes_have_expected_skills():
    records = load_golden_set()

    for record in records:
        assert "resume_id" in record
        assert "expected_skills" in record
        assert isinstance(record["expected_skills"], list)
        assert len(record["expected_skills"]) > 0


# --------------------------------------------------
# 2. Skill Normalization Tests
# --------------------------------------------------

def test_normalize_skill():
    result = normalize_skill("  PYTHON   Programming  ")

    assert result == "python programming"


# --------------------------------------------------
# 3. Individual Metric Tests
# --------------------------------------------------

def test_perfect_skill_extraction():
    expected = ["Python", "SQL", "Machine Learning"]
    predicted = ["Python", "SQL", "Machine Learning"]

    result = calculate_metrics(expected, predicted)

    assert result["true_positive"] == 3
    assert result["false_positive"] == 0
    assert result["false_negative"] == 0
    assert result["precision"] == 1.0
    assert result["recall"] == 1.0
    assert result["f1_score"] == 1.0


def test_missing_skill_reduces_recall():
    expected = ["Python", "SQL", "Excel"]
    predicted = ["Python", "SQL"]

    result = calculate_metrics(expected, predicted)

    assert result["true_positive"] == 2
    assert result["false_negative"] == 1
    assert result["recall"] < 1.0


def test_extra_skill_reduces_precision():
    expected = ["Python", "SQL"]
    predicted = ["Python", "SQL", "Docker"]

    result = calculate_metrics(expected, predicted)

    assert result["true_positive"] == 2
    assert result["false_positive"] == 1
    assert result["precision"] < 1.0


def test_case_insensitive_skill_matching():
    expected = ["Python", "SQL"]
    predicted = ["python", "sql"]

    result = calculate_metrics(expected, predicted)

    assert result["true_positive"] == 2
    assert result["precision"] == 1.0
    assert result["recall"] == 1.0


def test_prediction_count_mismatch():
    predictions = [["Python"]]

    with pytest.raises(ValueError):
        evaluate_predictions(predictions)


# --------------------------------------------------
# 4. Aggregate Evaluation Tests
# --------------------------------------------------

def test_evaluate_predictions_aggregate_metrics(monkeypatch):

    records = [
        {
            "resume_id": "resume_01",
            "expected_skills": ["Python", "SQL"]
        },
        {
            "resume_id": "resume_02",
            "expected_skills": ["Python", "Excel"]
        }
    ]

    monkeypatch.setattr(
        evaluator,
        "load_golden_set",
        lambda: records
    )

    predictions = [
        ["Python", "Docker"],
        ["Python", "Excel"]
    ]

    result = evaluator.evaluate_predictions(predictions)

    assert result["total_resumes"] == 2

    assert result["total_true_positive"] == 3
    assert result["total_false_positive"] == 1
    assert result["total_false_negative"] == 1

    assert result["precision"] == 0.75
    assert result["recall"] == 0.75
    assert result["f1_score"] == 0.75

    assert len(result["resume_results"]) == 2

    assert (
        result["resume_results"][0]["resume_id"]
        == "resume_01"
    )

    assert (
        result["resume_results"][1]["resume_id"]
        == "resume_02"
    )


def test_evaluate_predictions_perfect_results(monkeypatch):

    records = [
        {
            "resume_id": "resume_01",
            "expected_skills": ["Python", "SQL"]
        }
    ]

    monkeypatch.setattr(
        evaluator,
        "load_golden_set",
        lambda: records
    )

    predictions = [
        ["Python", "SQL"]
    ]

    result = evaluator.evaluate_predictions(predictions)

    assert result["precision"] == 1.0
    assert result["recall"] == 1.0
    assert result["f1_score"] == 1.0


def test_evaluate_predictions_zero_metrics(monkeypatch):

    records = [
        {
            "resume_id": "resume_01",
            "expected_skills": []
        },
        {
            "resume_id": "resume_02",
            "expected_skills": []
        }
    ]

    monkeypatch.setattr(
        evaluator,
        "load_golden_set",
        lambda: records
    )

    predictions = [
        [],
        []
    ]

    result = evaluator.evaluate_predictions(predictions)

    assert result["total_true_positive"] == 0
    assert result["total_false_positive"] == 0
    assert result["total_false_negative"] == 0

    assert result["precision"] == 0
    assert result["recall"] == 0
    assert result["f1_score"] == 0
