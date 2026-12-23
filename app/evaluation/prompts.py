
BASELINE_PROMPT = """
Extract technical skills from the resume.

Return only valid JSON in this format:

{
    "skills": []
}

Do not add explanations.

RESUME:
{resume_text}
"""


IMPROVED_PROMPT = """
You are an expert technical resume information extraction system.

TASK:
Identify every technical and professional skill explicitly
supported by the resume.

EXTRACTION RULES:

1. Extract programming languages, frameworks, libraries,
   databases, cloud platforms, tools and technical concepts.

2. Include skills mentioned in project descriptions,
   professional experience and education.

3. Recognize both full names and common technical terms.
   Example: Scikit-learn and sklearn refer to the same skill.

4. Preserve the standard name of each extracted skill.

5. Do not infer skills based on job titles or unrelated context.

6. Do not add skills that are not supported by the resume.

7. Remove duplicate skills.

8. Return an empty list if no skills are found.

OUTPUT:
Return valid JSON only:

{
    "skills": [
        "Python",
        "SQL"
    ]
}

Do not include Markdown or additional explanations.

RESUME:
{resume_text}
"""
