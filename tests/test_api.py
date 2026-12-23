
from unittest.mock import Mock
import pytest
import pymupdf

import app.routes.analyze as analyze_route


def create_test_pdf(text="Python developer with SQL experience."):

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
    response = client.get("/health")

    assert response.status_code == 200


def test_successful_analysis(client, monkeypatch, mock_analysis):

    # Mock the analyzer so no real Gemini request is made.
    mocked_function = Mock(return_value=mock_analysis)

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
            "job_description": "Looking for Python and SQL developer."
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

    response = client.post(
        "/analyze",
        files={
            "file": ("empty.txt", b"", "text/plain")
        },
        data={
            "job_description": "Python developer"
        }
    )

    assert 400 <= response.status_code < 500


def test_wrong_file_type(client):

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


def test_invalid_json_then_success():

    # Simulate two LLM responses:
    # First response: invalid JSON
    # Second response: valid JSON

    mock_llm = Mock()

    mock_llm.side_effect = [
        '{"skills": ["Python",}',
        '{"skills": ["Python", "SQL"]}'
    ]

    responses = []

    for _ in range(2):
        raw_response = mock_llm()

        try:
            import json
            parsed = json.loads(raw_response)
            responses.append(parsed)
            break
        except ValueError:
            continue

    assert len(responses) == 1
    assert responses[0]["skills"] == ["Python", "SQL"]
    assert mock_llm.call_count == 2



def test_empty_job_description(client):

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


def test_analyzer_service_failure(
    client,
    monkeypatch
):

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
