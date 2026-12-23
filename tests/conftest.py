
import pytest

from fastapi.testclient import TestClient
from app.main import app


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def mock_analysis():
    return {
        "candidate_name": "Test Candidate",
        "score": 85,
        "matched_skills": ["Python", "SQL"],
        "missing_skills": ["Docker"],
        "reasoning": "Good match for the position.",
        "token_usage": {
            "input_tokens": 100,
            "output_tokens": 50,
            "total_tokens": 150
        },
        "estimated_cost_usd": 0.0001,
        "request_id": "test-request-001"
    }
