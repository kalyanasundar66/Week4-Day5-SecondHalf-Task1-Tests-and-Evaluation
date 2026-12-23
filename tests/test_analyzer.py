
import json
from unittest.mock import Mock

import pytest
from pydantic import ValidationError

import app.services.analyzer as analyzer


def create_mock_response(data):
    response = Mock()
    response.text = json.dumps(data)

    response.usage_metadata = Mock(
        prompt_token_count=100,
        candidates_token_count=50,
        total_token_count=150
    )

    return response


def valid_analysis():
    return {
        "candidate_name": "Test Candidate",
        "score": 85,
        "matched_skills": ["Python", "SQL"],
        "missing_skills": ["Docker"],
        "reasoning": "Good match for the position."
    }


def setup_environment(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-api-key")
    monkeypatch.setenv(
        "GEMINI_MODEL",
        "gemini-3.5-flash-lite"
    )


def test_successful_analysis(monkeypatch):

    setup_environment(monkeypatch)

    mock_client = Mock()
    mock_client.models.generate_content.return_value = (
        create_mock_response(valid_analysis())
    )

    monkeypatch.setattr(
        analyzer.genai,
        "Client",
        lambda api_key: mock_client
    )

    result = analyzer.analyze_resume(
        "Python developer with SQL experience.",
        "Python developer"
    )

    assert result["candidate_name"] == "Test Candidate"
    assert result["score"] == 85
    assert result["matched_skills"] == ["Python", "SQL"]
    assert result["missing_skills"] == ["Docker"]
    assert result["token_usage"]["total_tokens"] == 150

    mock_client.models.generate_content.assert_called_once()


def test_invalid_json_then_success(monkeypatch):

    setup_environment(monkeypatch)

    mock_client = Mock()

    invalid_response = Mock()
    invalid_response.text = "{invalid json"

    valid_response = create_mock_response(valid_analysis())

    mock_client.models.generate_content.side_effect = [
        invalid_response,
        valid_response
    ]

    monkeypatch.setattr(
        analyzer.genai,
        "Client",
        lambda api_key: mock_client
    )

    result = analyzer.analyze_resume(
        "Python developer",
        "Python developer"
    )

    assert result["score"] == 85
    assert mock_client.models.generate_content.call_count == 2


def test_invalid_schema_then_success(monkeypatch):

    setup_environment(monkeypatch)

    invalid_data = valid_analysis()
    invalid_data["score"] = 150

    mock_client = Mock()

    mock_client.models.generate_content.side_effect = [
        create_mock_response(invalid_data),
        create_mock_response(valid_analysis())
    ]

    monkeypatch.setattr(
        analyzer.genai,
        "Client",
        lambda api_key: mock_client
    )

    result = analyzer.analyze_resume(
        "Python developer",
        "Python developer"
    )

    assert result["score"] == 85
    assert mock_client.models.generate_content.call_count == 2


def test_retry_exhausted(monkeypatch):

    setup_environment(monkeypatch)

    invalid_response = Mock()
    invalid_response.text = "{invalid json"

    mock_client = Mock()
    mock_client.models.generate_content.return_value = (
        invalid_response
    )

    monkeypatch.setattr(
        analyzer.genai,
        "Client",
        lambda api_key: mock_client
    )

    with pytest.raises(RuntimeError, match="failed after 3 attempts"):
        analyzer.analyze_resume(
            "Python developer",
            "Python developer"
        )

    assert mock_client.models.generate_content.call_count == 3


def test_empty_resume():

    with pytest.raises(
        ValueError,
        match="Resume text cannot be empty"
    ):
        analyzer.analyze_resume("", "Python developer")


def test_empty_job_description():

    with pytest.raises(
        ValueError,
        match="Job description cannot be empty"
    ):
        analyzer.analyze_resume(
            "Python developer",
            ""
        )


def test_missing_api_key(monkeypatch):

    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    with pytest.raises(
        RuntimeError,
        match="GEMINI_API_KEY is not configured"
    ):
        analyzer.analyze_resume(
            "Python developer",
            "Python developer"
        )


def test_api_failure(monkeypatch):

    setup_environment(monkeypatch)

    mock_client = Mock()

    mock_client.models.generate_content.side_effect = (
        Exception("Gemini API unavailable")
    )

    monkeypatch.setattr(
        analyzer.genai,
        "Client",
        lambda api_key: mock_client
    )

    with pytest.raises(Exception, match="Gemini API unavailable"):
        analyzer.analyze_resume(
            "Python developer",
            "Python developer"
        )
