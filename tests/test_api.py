
from unittest.mock import Mock

import pytest
import pymupdf

import app.routes.analyze as analyze_route
import app.services.analyzer as analyzer


def create_test_pdf(text="Python developer with SQL experience."):
    """Create a PDF in memory for upload tests."""

    document = pymupdf.open()
    page = document.new_page()

    if text:
        page.insert_text(
            (72, 72),
            text
        )

    pdf_bytes = document.tobytes()
    document.close()

    return pdf_bytes


def test_health_endpoint(client):
    """Check that the health endpoint responds successfully."""

    response = client.get("/health")

    assert response.status_code == 200


def test_successful_analysis(client, monkeypatch, mock_analysis):
    """Test successful resume analysis through the API."""

    mocked_function = Mock(
        return_value=mock_analysis
    )

    monkeypatch.setattr(
        analyze_route,
        "analyze_resume",
        mocked_function
    )

    response = client.post(
        "/analyze",
        files={
            "file": (
                "resume.txt",
                b"Python developer with SQL experience.",
                "text/plain"
            )
        },
        data={
            "job_description": (
                "Looking for Python and SQL developer."
            )
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["candidate_name"] == "Test Candidate"
    assert data["score"] == 85
    assert "Python" in data["matched_skills"]
    assert data["token_usage"]["total_tokens"] == 150

    mocked_function.assert_called_once()


def test_empty_resume_file(client):
    """Check that an empty resume file is rejected."""

    response = client.post(
        "/analyze",
        files={
            "file": (
                "empty.txt",
                b"",
                "text/plain"
            )
        },
        data={
            "job_description": "Python developer"
        }
    )

    assert 400 <= response.status_code < 500


def test_wrong_file_type(client):
    """Check that unsupported file types are rejected."""

    response = client.post(
        "/analyze",
        files={
            "file": (
                "resume.exe",
                b"Invalid file content",
                "application/octet-stream"
            )
        },
        data={
            "job_description": "Python developer"
        }
    )

    assert 400 <= response.status_code < 500


def test_invalid_json_then_success(client, monkeypatch):
    """
    Test the complete API flow when Gemini first returns
    invalid JSON and then returns valid JSON.

    The real analyzer retry logic is exercised.
    Only the external Gemini client is mocked.
    """

    # Configure the test environment.
    monkeypatch.setenv(
        "GEMINI_API_KEY",
        "test-api-key"
    )

    monkeypatch.setenv(
        "GEMINI_MODEL",
        "gemini-3.5-flash-lite"
    )

    # First Gemini response: invalid JSON.
    invalid_response = Mock()
    invalid_response.text = '{"score": 85, invalid JSON'

    # Second Gemini response: valid JSON.
    valid_response = Mock()

    valid_response.text = """
    {
        "candidate_name": "Test Candidate",
        "score": 85,
        "matched_skills": ["Python", "SQL"],
        "missing_skills": ["Docker"],
        "reasoning": "Candidate matches most required skills."
    }
    """

    valid_response.usage_metadata = Mock(
        prompt_token_count=100,
        candidates_token_count=50,
        total_token_count=150
    )

    # Mock Gemini to return invalid JSON first,
    # followed by valid JSON on the retry.
    mock_client = Mock()

    mock_client.models.generate_content.side_effect = [
        invalid_response,
        valid_response
    ]

    monkeypatch.setattr(
        analyzer.genai,
        "Client",
        lambda api_key: mock_client
    )

    # Send a real request through FastAPI TestClient.
    response = client.post(
        "/analyze",
        files={
            "file": (
                "resume.txt",
                b"Python developer with SQL experience.",
                "text/plain"
            )
        },
        data={
            "job_description": (
                "Looking for a Python and SQL developer."
            )
        }
    )

    # Verify API response.
    assert response.status_code == 200

    data = response.json()

    assert data["candidate_name"] == "Test Candidate"
    assert data["score"] == 85
    assert data["matched_skills"] == ["Python", "SQL"]
    assert data["missing_skills"] == ["Docker"]

    # Verify Gemini was called twice:
    # first for invalid JSON, second for the retry.
    assert (
        mock_client.models.generate_content.call_count
        == 2
    )


def test_empty_job_description(client):
    """Check that an empty job description is rejected."""

    response = client.post(
        "/analyze",
        files={
            "file": (
                "resume.txt",
                b"Python developer with SQL experience.",
                "text/plain"
            )
        },
        data={
            "job_description": "   "
        }
    )

    assert response.status_code == 400

    assert response.json()["detail"] == (
        "Job description cannot be empty."
    )


def test_invalid_utf8_text_file(client):
    """Check that invalid UTF-8 text files are rejected."""

    response = client.post(
        "/analyze",
        files={
            "file": (
                "resume.txt",
                b"\xff\xfe\xfa",
                "text/plain"
            )
        },
        data={
            "job_description": "Python developer"
        }
    )

    assert response.status_code == 400

    assert response.json()["detail"] == (
        "Invalid text file encoding."
    )


def test_successful_pdf_upload(
    client,
    monkeypatch,
    mock_analysis
):
    """Test successful PDF resume upload."""

    pdf_content = create_test_pdf()

    mocked_function = Mock(
        return_value=mock_analysis
    )

    monkeypatch.setattr(
        analyze_route,
        "analyze_resume",
        mocked_function
    )

    response = client.post(
        "/analyze",
        files={
            "file": (
                "resume.pdf",
                pdf_content,
                "application/pdf"
            )
        },
        data={
            "job_description": "Python developer"
        }
    )

    assert response.status_code == 200

    assert response.json()["candidate_name"] == (
        "Test Candidate"
    )

    mocked_function.assert_called_once()


def test_corrupt_pdf_upload(client):
    """Check that a corrupt PDF is rejected."""

    response = client.post(
        "/analyze",
        files={
            "file": (
                "corrupt.pdf",
                b"This is not a valid PDF document.",
                "application/pdf"
            )
        },
        data={
            "job_description": "Python developer"
        }
    )

    assert response.status_code == 400

    assert response.json()["detail"] == (
        "Unable to read PDF file."
    )


def test_pdf_without_readable_text(client):
    """Check that a PDF without readable text is rejected."""

    pdf_content = create_test_pdf(text="")

    response = client.post(
        "/analyze",
        files={
            "file": (
                "empty_content.pdf",
                pdf_content,
                "application/pdf"
            )
        },
        data={
            "job_description": "Python developer"
        }
    )

    assert response.status_code == 400

    assert response.json()["detail"] == (
        "No readable text found in resume."
    )


def test_analyzer_service_failure(client, monkeypatch):
    """Check API handling when the analyzer service fails."""

    mocked_function = Mock(
        side_effect=RuntimeError(
            "Simulated LLM failure"
        )
    )

    monkeypatch.setattr(
        analyze_route,
        "analyze_resume",
        mocked_function
    )

    response = client.post(
        "/analyze",
        files={
            "file": (
                "resume.txt",
                b"Python developer with SQL experience.",
                "text/plain"
            )
        },
        data={
            "job_description": "Python developer"
        }
    )

    assert response.status_code == 500

    assert response.json()["detail"] == (
        "Resume analysis failed."
    )

    mocked_function.assert_called_once()
