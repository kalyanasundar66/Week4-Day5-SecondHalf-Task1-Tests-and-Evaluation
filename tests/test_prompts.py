
from app.evaluation.prompts import (
    BASELINE_PROMPT,
    IMPROVED_PROMPT
)


def test_baseline_prompt_exists():
    assert isinstance(BASELINE_PROMPT, str)
    assert len(BASELINE_PROMPT.strip()) > 0


def test_improved_prompt_exists():
    assert isinstance(IMPROVED_PROMPT, str)
    assert len(IMPROVED_PROMPT.strip()) > 0


def test_improved_prompt_has_extraction_rules():
    prompt = IMPROVED_PROMPT.lower()

    assert "extract" in prompt
    assert "skills" in prompt
    assert "do not" in prompt


def test_improved_prompt_has_json_output():
    assert '"skills"' in IMPROVED_PROMPT


def test_improved_prompt_contains_resume_placeholder():
    assert "{resume_text}" in IMPROVED_PROMPT
