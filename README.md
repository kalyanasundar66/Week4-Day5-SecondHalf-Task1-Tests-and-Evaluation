# AI Resume Analyzer – Tests and Evaluation

A Python-based AI Resume Analyzer project focused on testing, evaluating, and improving an LLM-powered resume analysis application.

This project demonstrates automated API testing, mocked LLM responses, skill extraction evaluation, prompt improvement, consistency measurement, and code coverage analysis.

---

## 1. Project Overview

The AI Resume Analyzer processes resume content and job descriptions using the Google Gemini language model and returns structured candidate analysis.

This project focuses on validating the reliability and quality of the application through:

- Automated pytest testing.
- FastAPI endpoint testing using TestClient.
- Mocked Gemini API responses.
- Invalid JSON handling and retry testing.
- Empty file and unsupported file type validation.
- Golden dataset evaluation using eight sample resumes.
- Skill extraction precision, recall, and F1-score calculation.
- Baseline and improved prompt comparison.
- Repeated evaluation to measure score consistency.
- Code coverage measurement using pytest-cov.

## 2. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| FastAPI | REST API development |
| Google Gemini API | LLM-powered resume analysis |
| Pydantic | Structured data validation |
| Pytest | Automated testing |
| FastAPI TestClient | API endpoint testing |
| Pytest-cov | Code coverage |
| Python-dotenv | Environment configuration |
| PyMuPDF | PDF text extraction |
| JSON | Structured evaluation reports |

**LLM Model:** `gemini-3.5-flash-lite`

## 3. Project Structure

```text
Tests and Evaluation/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   │
│   ├── routes/
│   │   ├── __init__.py
│   │   └── analyze.py
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   └── analyzer.py
│   │
│   └── evaluation/
│       ├── __init__.py
│       ├── evaluator.py
│       ├── prompts.py
│       └── run_evaluation.py
│
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_analyzer.py
│   ├── test_api.py
│   ├── test_evaluation.py
│   ├── test_prompts.py
│   ├── test_run_evaluation.py
│   │
│   └── golden_set/
│       ├── resume_01.json
│       ├── resume_02.json
│       ├── resume_03.json
│       ├── resume_04.json
│       ├── resume_05.json
│       ├── resume_06.json
│       ├── resume_07.json
│       └── resume_08.json
│
├── outputs/
│   ├── .gitkeep
│   ├── evaluation_before.json
│   └── evaluation_after.json
│
├── .gitignore
├── pytest.ini
├── requirements.txt
└── README.md
```

**Security note:** The `.env` file is created locally and excluded from Git. Never commit your Gemini API key.

## 4. Installation and Setup

### Prerequisites

- Python 3.11 or later
- Google Gemini API key
- Git
- VS Code or another Python IDE

### Step 1: Clone the repository

```bash
git clone https://github.com/kalyanasundar66/Week4-Day5-SecondHalf-Task1-Tests-and-Evaluation.git
```

### Step 2: Navigate to the project

```bash
cd Week4-Day5-SecondHalf-Task1-Tests-and-Evaluation
```

### Step 3: Create a virtual environment

```powershell
python -m venv .venv
```

Activate it:

```powershell
.venv\Scripts\Activate.ps1
```

### Step 4: Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### Step 5: Configure environment variables

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
```

Do not commit the `.env` file or expose your API key.

## 5. Running the Application

Start the FastAPI application:

```powershell
uvicorn app.main:app --reload
```

Open API documentation:

```text
http://127.0.0.1:8000/docs
```

### Available endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Checks API health |
| POST | `/analyze` | Analyzes an uploaded resume against a job description |

The `/analyze` endpoint accepts a resume file and job description and returns structured candidate analysis, matching information, token usage, and estimated cost.

## 6. Automated Testing

The project uses pytest to validate the application, API endpoints, evaluation logic, and prompt behaviour.

### 6.1 Analyzer service tests

**File:** `tests/test_analyzer.py`

The analyzer tests cover:

- Successful resume analysis.
- Invalid JSON followed by successful retry.
- Invalid schema followed by successful retry.
- Retry exhaustion.
- Empty resume validation.
- Empty job description validation.
- Missing API key.
- Gemini API failure handling.

### 6.2 API tests

**File:** `tests/test_api.py`

The API tests use FastAPI TestClient and mocked Gemini responses.

They cover:

- Health endpoint.
- Successful resume analysis.
- Invalid JSON followed by successful retry through the API.
- Empty resume file.
- Unsupported file type.
- Empty job description.
- Invalid UTF-8 text file.
- Successful PDF upload.
- Corrupt PDF upload.
- PDF without readable text.
- Analyzer service failure.

The invalid JSON retry test exercises the actual analyzer retry logic through a real FastAPI TestClient request. Only the external Gemini client is mocked.

### 6.3 Evaluation tests

**File:** `tests/test_evaluation.py`

These tests cover:

- Golden dataset validation.
- Expected skill validation.
- Skill normalization.
- Precision calculation.
- Recall calculation.
- F1-score calculation.
- Missing skill handling.
- Extra skill handling.
- Case-insensitive skill matching.
- Prediction count mismatch.
- Aggregate evaluation metrics.

### 6.4 Prompt tests

**File:** `tests/test_prompts.py`

These tests validate:

- Baseline prompt existence.
- Improved prompt existence.
- Skill extraction rules.
- JSON output instructions.
- Resume text placeholder.

### 6.5 Evaluation pipeline tests

**File:** `tests/test_run_evaluation.py`

These tests cover:

- Average F1-score difference calculation.
- Evaluation report generation.
- Request pacing.
- Retryable and non-retryable API error handling.
- Prompt preparation.
- Resume text validation.
- Gemini response validation.
- Duplicate skill removal.
- Temporary API error retry.
- Retry limit handling.
- Overall evaluation metrics.
- Empty dataset handling.
- Complete evaluation pipeline validation.

## 7. Running the Tests

### Run all tests

```powershell
python -m pytest -v
```

### Run API tests

```powershell
python -m pytest tests/test_api.py -v
```

### Run analyzer tests

```powershell
python -m pytest tests/test_analyzer.py -v
```

### Run evaluation tests

```powershell
python -m pytest tests/test_evaluation.py -v
```

### Run evaluation pipeline tests

```powershell
python -m pytest tests/test_run_evaluation.py -v
```

### Run tests with coverage

```powershell
python -m pytest --cov=app --cov-report=term-missing --cov-report=html
```

Open the generated HTML coverage report:

```text
htmlcov/index.html
```

## 8. Test Results

The latest recorded pytest execution completed successfully.

### Test suite summary

| Test suite | Tests passed |
|---|---:|
| Analyzer tests | 8 |
| API tests | 11 |
| Evaluation tests | 11 |
| Prompt tests | 5 |
| Evaluation pipeline tests | 46 |
| **Total** | **81** |

### Test execution result

```text
81 passed
0 failed
```

**Total tests:** 81

**Passed:** 81

**Failed:** 0

All 81 automated tests passed successfully.

## 9. Code Coverage Report

Code coverage was measured using pytest-cov.

### Coverage results

| Module | Statements | Missing | Coverage |
|---|---:|---:|---:|
| evaluator.py | 39 | 0 | 100% |
| prompts.py | 2 | 0 | 100% |
| run_evaluation.py | 151 | 1 | 99% |
| main.py | 7 | 0 | 100% |
| routes/analyze.py | 33 | 0 | 100% |
| services/analyzer.py | 54 | 1 | 98% |
| **Total** | **286** | **2** | **99%** |

### Uncovered statements

Two statements remain uncovered:

- `app/evaluation/run_evaluation.py` – line 661.
- `app/services/analyzer.py` – line 97.

**Overall code coverage: 99%.**

The automated tests exercise nearly all measured application statements. The two uncovered statements are documented for future testing improvements.

## 10. Golden Dataset Evaluation

A golden dataset containing eight sample resumes was created to evaluate skill extraction quality.

Each JSON record contains:

- Resume ID.
- Candidate name.
- Resume text.
- Expected skills.

The evaluation pipeline extracts skills from each resume and compares the predictions against the expected skills.

The evaluator calculates true positives, false positives, false negatives, precision, recall, and F1-score.

### Evaluation metrics

**Precision**

Measures how many extracted skills are correct.

\[
Precision = \frac{TP}{TP+FP}
\]

**Recall**

Measures how many expected skills were successfully extracted.

\[
Recall = \frac{TP}{TP+FN}
\]

**F1-score**

Measures the balance between precision and recall.

\[
F1 = 2 \times \frac{Precision \times Recall}{Precision+Recall}
\]

Where:

- TP = True Positives.
- FP = False Positives.
- FN = False Negatives.

These metrics evaluate skill extraction quality rather than overall candidate-job matching accuracy.

## 11. Baseline vs Improved Prompt Evaluation

The baseline prompt was compared with an improved prompt using the same eight-resume golden dataset.

### Baseline prompt

The baseline prompt used simple instructions to extract technical skills and return JSON.

### Biggest weakness identified

The baseline prompt generated one unsupported skill:

- Resume: `resume_03`
- False-positive skill: `Machine Learning`
- Expected skills included TensorFlow, PyTorch, Scikit-learn, and Deep Learning.

This increased false positives and reduced precision.

### Prompt improvement

The improved prompt introduced more explicit extraction rules:

1. Extract skills supported by the resume.
2. Include skills mentioned in projects, professional experience, and education.
3. Recognize full names and common technical terminology.
4. Use standard skill names.
5. Do not infer skills from job titles or unrelated context.
6. Do not add unsupported skills.
7. Remove duplicate skills.
8. Return valid JSON only.

### Actual evaluation results

| Metric | Baseline Prompt | Improved Prompt |
|---|---:|---:|
| Total resumes | 8 | 8 |
| True positives | 39 | 39 |
| False positives | 1 | 0 |
| False negatives | 0 | 0 |
| Precision | 0.975 | 1.000 |
| Recall | 1.000 | 1.000 |
| F1-score | 0.9873 | 1.000 |

### Improvement observed

- Precision increased from 0.975 to 1.000.
- Recall remained at 1.000.
- F1-score increased from 0.9873 to 1.000.
- The false-positive `Machine Learning` extraction in `resume_03` was eliminated.
- All eight resumes achieved perfect measured precision, recall, and F1-score after prompt improvement.

**Important:** These are actual observed results on the current eight-resume golden dataset. They do not guarantee perfect extraction performance on larger or real-world resume datasets.

## 12. Consistency Evaluation

The improved prompt was executed twice using the same eight-resume golden dataset.

Both runs used:

- Model: `gemini-3.5-flash-lite`
- Temperature: `0`
- Golden dataset size: 8 resumes
- Same improved prompt.

### Results

| Metric | Improved Run 1 | Improved Run 2 |
|---|---:|---:|
| Precision | 1.000 | 1.000 |
| Recall | 1.000 | 1.000 |
| F1-score | 1.000 | 1.000 |

### Average score difference

The evaluation calculates the average absolute per-resume F1-score difference between the two improved-prompt runs.

\[
Average\ Difference =
\frac{\sum_{i=1}^{n}|F1_{run1,i}-F1_{run2,i}|}{n}
\]

Recorded result:

```text
Average per-resume F1-score difference: 0.0
```

Both runs produced identical measured F1-scores for all eight resumes.

This indicates consistent extraction scores across the two observed runs on the current golden dataset.

**Note:** This is the average F1-score difference, not the difference between candidate-job matching scores.

## 13. Evaluation Reports

The evaluation pipeline saves JSON reports in the `outputs/` directory.

| File | Description |
|---|---|
| `evaluation_before.json` | Baseline prompt evaluation results |
| `evaluation_after.json` | Baseline results, improved prompt results, second improved run, and score stability |

Run the evaluation pipeline:

```powershell
python -m app.evaluation.run_evaluation
```

A valid Gemini API key is required for live evaluation.

The pipeline:

1. Loads the configured Gemini model.
2. Reads the eight-resume golden dataset.
3. Evaluates the baseline prompt.
4. Evaluates the improved prompt.
5. Executes the improved prompt a second time.
6. Calculates precision, recall, and F1-score.
7. Calculates average per-resume F1-score difference.
8. Saves the evaluation reports as JSON files.

The automated pytest suite uses mocked responses and does not require live Gemini API calls.

## 14. Key Learnings

Through this project, the following concepts were practised:

- Automated testing of LLM-powered applications.
- FastAPI endpoint testing using TestClient.
- Mocking external LLM API responses.
- Invalid JSON handling and retry testing.
- Structured JSON validation.
- File upload validation.
- Golden dataset creation.
- Skill extraction evaluation.
- Precision, recall, and F1-score calculation.
- Baseline and improved prompt comparison.
- Consistency measurement across repeated runs.
- Code coverage analysis using pytest-cov.
- Identification of uncovered application statements.

## 15. Limitations

- The golden dataset contains only eight sample resumes.
- Evaluation results may differ on larger and more diverse datasets.
- LLM responses can vary depending on model behaviour.
- Perfect results on the current dataset do not establish universal extraction accuracy.
- Live evaluation requires Gemini API access and available API quota.
- The current coverage report contains two uncovered statements.

## 16. Future Improvements

- Expand the golden dataset with more diverse resumes.
- Add additional edge-case and multilingual resume tests.
- Evaluate multiple LLM models.
- Add detailed field-level evaluation.
- Introduce continuous integration using GitHub Actions.
- Add regression tests for future prompt changes.
- Improve fairness evaluation across different resume formats and candidate backgrounds.
- Add tests for currently uncovered statements.

## 17. Author

**Kalyana Sundar**

GitHub: https://github.com/kalyanasundar66

Repository:

https://github.com/kalyanasundar66/Week4-Day5-SecondHalf-Task1-Tests-and-Evaluation

---

## Project Status

| Item | Result |
|---|---|
| Automated tests | 81 passed |
| Failed tests | 0 |
| Code coverage | 99% |
| Golden dataset | 8 resumes |
| Baseline precision | 0.975 |
| Improved precision | 1.000 |
| Baseline recall | 1.000 |
| Improved recall | 1.000 |
| Improved F1-score | 1.000 |
| Average per-resume F1 difference | 0.0 |

**Status: Tests and evaluation completed successfully.**