# AI Resume Analyzer – Tests and Evaluation

A Python-based AI Resume Analyzer that extracts structured information from resumes, evaluates candidates against job descriptions, and validates application quality through automated testing and prompt evaluation.

This project focuses on API testing, LLM response validation, retry handling, golden dataset evaluation, prompt improvement, consistency testing, and code coverage measurement.

---

## 1. Project Overview

The AI Resume Analyzer accepts resume content and a job description, processes the information using the Google Gemini language model, and returns structured candidate analysis.

The project includes:

- Resume analysis using an LLM.
- Structured JSON extraction and validation.
- Retry handling for invalid JSON and schema responses.
- FastAPI endpoint testing using TestClient.
- Mocked Gemini API testing using pytest.
- Validation of empty, invalid, and corrupt resume files.
- Golden dataset evaluation using eight sample resumes.
- Precision, recall, and F1-score calculation.
- Baseline and improved prompt comparison.
- Repeated evaluation to measure consistency.
- Automated test coverage measurement using pytest-cov.

## 2. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| FastAPI | REST API development |
| Google Gemini API | AI-powered resume analysis |
| Pydantic | Structured data validation |
| Pytest | Automated testing |
| FastAPI TestClient | API endpoint testing |
| Pytest-cov | Code coverage measurement |
| Python-dotenv | Environment variable management |
| PyMuPDF | PDF text extraction |
| JSON | Structured extraction and evaluation reports |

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

**Note:** The `.env` file is created locally and is excluded from Git. Never commit your Gemini API key.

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

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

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

Open the API documentation:

```text
http://127.0.0.1:8000/docs
```

### Available endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Checks API health |
| POST | `/analyze` | Analyzes an uploaded resume against a job description |

The `/analyze` endpoint accepts a resume file and a job description and returns structured candidate analysis, matching information, token usage, and estimated cost as implemented by the API.

## 6. Automated Testing

The project uses pytest to test application functionality, API endpoints, evaluation logic, and prompt behaviour.

### 6.1 Analyzer service tests

The analyzer service tests cover:

- Successful resume analysis.
- Invalid JSON followed by successful retry.
- Invalid schema followed by successful retry.
- Retry exhaustion.
- Empty resume validation.
- Empty job description validation.
- Missing API key.
- Gemini API failure handling.

**Test file:** `tests/test_analyzer.py`

### 6.2 API tests

The API tests cover:

- Health endpoint.
- Successful analysis.
- Empty resume file.
- Unsupported file type.
- Invalid JSON followed by successful retry through the API.
- Empty job description.
- Invalid UTF-8 text file.
- Successful PDF upload.
- Corrupt PDF upload.
- PDF without readable text.
- Analyzer service failure.

The invalid JSON retry test uses FastAPI TestClient and mocks the Gemini client. It verifies that the actual analyzer retry logic is executed without making a real Gemini API request.

**Test file:** `tests/test_api.py`

### 6.3 Evaluation tests

The evaluation tests cover:

- Golden dataset validation.
- Expected skill validation.
- Skill normalization.
- Precision and recall calculations.
- Missing skill handling.
- Extra skill handling.
- Case-insensitive skill matching.
- Prediction count mismatch.
- Aggregate evaluation metrics.

**Test file:** `tests/test_evaluation.py`

### 6.4 Prompt tests

The prompt tests cover:

- Baseline prompt validation.
- Improved prompt validation.
- Improved prompt extraction rules.
- JSON output instructions.
- Resume placeholder validation.

**Test file:** `tests/test_prompts.py`

### 6.5 Evaluation pipeline tests

The evaluation pipeline tests cover:

- Score difference calculation.
- Evaluation report generation.
- Request pacing.
- Retryable and non-retryable error handling.
- Prompt preparation.
- Resume text validation.
- Gemini response validation.
- Duplicate skill removal.
- Temporary API error retry.
- Retry limit handling.
- Overall evaluation metrics.
- Empty dataset handling.
- Complete evaluation pipeline validation.

**Test file:** `tests/test_run_evaluation.py`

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

### Run evaluation pipeline tests

```powershell
python -m pytest tests/test_run_evaluation.py -v
```

### Run tests with coverage

```powershell
python -m pytest --cov=app --cov-report=term-missing --cov-report=html
```

### Open the HTML coverage report

After generating the report, open:

```text
htmlcov/index.html
```

## 8. Test Results

The following results were verified from the latest pytest execution.

### Test suite summary

| Test suite | Tests passed |
|---|---:|
| Analyzer tests | 8 |
| API tests | 11 |
| Evaluation tests | 11 |
| Prompt tests | 5 |
| Evaluation pipeline tests | 46 |
| **Total** | **81** |

### Final test execution

```text
=====================================================
81 passed in 1.60s
=====================================================
```

- Total tests: **81**
- Passed: **81**
- Failed: **0**

All automated tests passed successfully.

## 9. Code Coverage Report

The coverage report was generated using pytest-cov.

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

Only two statements remain uncovered:

- `app/evaluation/run_evaluation.py` – line 661.
- `app/services/analyzer.py` – line 97.

**Overall code coverage: 99%.**

This indicates that the automated test suite exercises nearly all measured application statements. The remaining uncovered statements are identified above for future testing improvements.

## 10. Golden Dataset Evaluation

A golden dataset containing eight sample resumes was created for evaluating skill extraction quality.

Each JSON record contains the resume information and expected skills used as the reference for evaluation.

The evaluator compares the extracted skills against the expected skills and calculates precision, recall, and F1-score.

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

- TP = True Positives
- FP = False Positives
- FN = False Negatives

## 11. Baseline vs Improved Prompt Evaluation

The baseline prompt was compared with an improved prompt using the same eight-resume golden dataset.

The baseline prompt used simpler extraction instructions.

The improved prompt introduced clearer extraction rules, including:

- Extract skills supported by the resume.
- Include skills mentioned in professional experience, projects, and education.
- Normalize skill names and common terminology.
- Avoid inferring unsupported skills from job titles or context.
- Remove duplicate skills.
- Return valid JSON in the required format.

### Actual evaluation results

| Metric | Baseline Prompt | Improved Prompt |
|---|---:|---:|
| Precision | 0.975 | 1.000 |
| Recall | 1.000 | 1.000 |
| F1-score | 0.9873 | 1.000 |

### Improvement observed

- Precision improved from 0.975 to 1.000.
- Recall remained at 1.000.
- F1-score improved from 0.9873 to 1.000.
- The improved prompt achieved perfect measured extraction metrics on the eight-resume golden dataset.

The baseline prompt produced one imperfect result for `resume_03`, with precision of 0.8 and recall of 1.0 because of one false-positive skill: `Machine Learning`.

The improved prompt removed this false-positive extraction.

All eight resumes achieved precision, recall, and F1-score of 1.0 with the improved prompt.

**Important:** These results represent observed performance on this particular eight-resume golden dataset. They do not guarantee perfect extraction accuracy on larger or real-world resume datasets.

## 12. Consistency Evaluation

The improved prompt was executed twice using the same eight-resume golden dataset.

### Results

| Metric | Improved Run 1 | Improved Run 2 |
|---|---:|---:|
| Precision | 1.000 | 1.000 |
| Recall | 1.000 | 1.000 |
| F1-score | 1.000 | 1.000 |

### Average per-resume F1-score difference

```text
0.0
```

Both evaluation runs produced identical measured F1-scores for all eight resumes.

This demonstrates consistency across the two observed evaluation runs on the current golden dataset.

## 13. Evaluation Reports

The evaluation pipeline generates JSON reports in the `outputs/` directory.

| File | Description |
|---|---|
| `evaluation_before.json` | Baseline prompt evaluation results |
| `evaluation_after.json` | Improved prompt evaluation results |

Run the evaluation pipeline using:

```powershell
python -m app.evaluation.run_evaluation
```

The pipeline:

1. Loads the configured Gemini model.
2. Reads the golden dataset.
3. Evaluates the baseline prompt.
4. Evaluates the improved prompt.
5. Executes the improved prompt a second time.
6. Calculates precision, recall, and F1-score.
7. Calculates the average per-resume F1-score difference.
8. Saves the evaluation reports in JSON format.

A valid Gemini API key is required to run the live evaluation pipeline.

The automated pytest suite uses mocked responses for its tests, so running the test suite does not require real Gemini API calls.

## 14. Key Learnings

Through this project, the following concepts were practised:

- Writing automated tests for LLM-powered applications.
- Testing FastAPI endpoints using TestClient.
- Mocking external Gemini API responses.
- Testing invalid JSON and retry mechanisms.
- Validating structured JSON outputs.
- Testing file upload and input validation.
- Building a golden dataset for evaluation.
- Measuring extraction quality using precision, recall, and F1-score.
- Comparing baseline and improved prompts.
- Checking consistency across repeated evaluation runs.
- Measuring code coverage using pytest-cov.
- Identifying uncovered code statements.

## 15. Limitations

- The golden dataset contains only eight sample resumes.
- Evaluation metrics may differ with larger or more diverse datasets.
- LLM outputs can vary depending on model behaviour and configuration.
- A perfect score on the current dataset does not establish universal extraction accuracy.
- Live evaluation requires Gemini API access and available API quota.
- The current coverage report contains two uncovered statements.

## 16. Future Improvements

- Expand the golden dataset with more diverse resumes.
- Add additional edge-case and multilingual resume tests.
- Evaluate extraction performance across multiple LLM models.
- Add more detailed field-level evaluation.
- Introduce continuous integration using GitHub Actions.
- Add regression tests for future prompt changes.
- Improve fairness evaluation across different resume formats and candidate backgrounds.
- Add additional tests for currently uncovered statements.

## 17. Author

**Kalyana Sundar**

GitHub: https://github.com/kalyanasundar66

Repository:

https://github.com/kalyanasundar66/Week4-Day5-SecondHalf-Task1-Tests-and-Evaluation

---

## Project Status

**Automated tests:** 81 passed

**Failed tests:** 0

**Overall code coverage:** 99%

**Golden dataset:** 8 resumes

**Improved prompt F1-score:** 1.000

**Average per-resume F1-score difference:** 0.0

**Status:** Tests and evaluation completed successfully.