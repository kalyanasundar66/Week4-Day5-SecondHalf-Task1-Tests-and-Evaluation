
import json
import os
import logging
import uuid

from dotenv import load_dotenv
from google import genai
from pydantic import BaseModel, Field, ValidationError


load_dotenv()

logger = logging.getLogger(__name__)


class ResumeAnalysis(BaseModel):
    candidate_name: str | None = None
    score: int = Field(ge=0, le=100)
    matched_skills: list[str]
    missing_skills: list[str]
    reasoning: str
    token_usage: dict = Field(default_factory=dict)
    estimated_cost_usd: float = Field(default=0.0, ge=0)


SYSTEM_PROMPT = """
You are an expert AI resume analyzer.

Analyze the candidate's resume against the job description.

Return only valid JSON with these fields:
{
    "candidate_name": "Candidate name or null",
    "score": 0,
    "matched_skills": [],
    "missing_skills": [],
    "reasoning": "Brief explanation"
}

Rules:
1. Score must be between 0 and 100.
2. Only include skills supported by the resume.
3. Do not invent candidate information.
4. Identify skills required by the job description.
5. Explain the matching result clearly.
"""


def analyze_resume(resume_text, job_description, max_retries=3):

    if not resume_text or not resume_text.strip():
        raise ValueError("Resume text cannot be empty.")

    if not job_description or not job_description.strip():
        raise ValueError("Job description cannot be empty.")

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not configured.")

    model = os.getenv(
        "GEMINI_MODEL",
        "gemini-3.5-flash-lite"
    ).strip()

    client = genai.Client(api_key=api_key)

    prompt = f"""
{SYSTEM_PROMPT}

RESUME:
{resume_text}

JOB DESCRIPTION:
{job_description}
"""

    last_error = None

    for attempt in range(1, max_retries + 1):

        try:
            response = client.models.generate_content(
                model=model,
                contents=prompt,
                config={
                    "temperature": 0,
                    "response_mime_type": "application/json"
                }
            )

            raw_output = response.text

            if not raw_output:
                raise ValueError("Empty response from Gemini.")

            data = json.loads(raw_output)

            validated = ResumeAnalysis.model_validate(data)

            usage = getattr(response, "usage_metadata", None)

            input_tokens = getattr(
                usage,
                "prompt_token_count",
                0
            ) or 0

            output_tokens = getattr(
                usage,
                "candidates_token_count",
                0
            ) or 0

            total_tokens = getattr(
                usage,
                "total_token_count",
                input_tokens + output_tokens
            ) or 0

            # Estimated cost must be configured using the
            # applicable model pricing before reporting it.
            estimated_cost = 0.0

            result = validated.model_dump()

            result["token_usage"] = {
                "input_tokens": input_tokens,
                "output_tokens": output_tokens,
                "total_tokens": total_tokens
            }

            result["estimated_cost_usd"] = estimated_cost
            result["request_id"] = str(uuid.uuid4())

            logger.info(
                "Resume analysis succeeded on attempt %s",
                attempt
            )

            return result

        except (
            json.JSONDecodeError,
            ValidationError,
            ValueError
        ) as error:

            last_error = error

            logger.warning(
                "Resume analysis validation failed on attempt %s: %s",
                attempt,
                str(error)
            )

            prompt = f"""
{SYSTEM_PROMPT}

Your previous response was invalid.

Validation error:
{str(error)}

Return corrected valid JSON only.

RESUME:
{resume_text}

JOB DESCRIPTION:
{job_description}
"""

        except Exception:
            logger.exception(
                "Gemini request failed on attempt %s",
                attempt
            )
            raise

    raise RuntimeError(
        f"Resume analysis failed after {max_retries} attempts: "
        f"{last_error}"
    )
