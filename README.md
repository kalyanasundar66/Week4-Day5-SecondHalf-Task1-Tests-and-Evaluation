# AI Resume Analyzer – Tests and Evaluation

A Python-based AI Resume Analyzer that extracts structured information from resumes, evaluates candidates against job descriptions, and provides automated testing and prompt-quality evaluation.

This project focuses on validating API behaviour, testing LLM responses, evaluating extraction accuracy using a golden dataset, comparing prompt versions, and measuring code coverage.

---

## 1. Project Overview

The AI Resume Analyzer accepts resume content and a job description, processes the information using a Gemini language model, and returns structured analysis.

The project includes:

- Resume analysis using an LLM.
- Structured JSON extraction and validation.
- Retry handling for invalid LLM responses.
- FastAPI endpoint testing.
- Mocked LLM testing using pytest.
- Golden dataset evaluation using eight sample resumes.
- Precision, recall, and F1-score calculation.
- Baseline and improved prompt comparison.
- Repeated evaluation to measure consistency.
- Code coverage measurement using pytest-cov.

## 2. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| FastAPI | REST API |
| Google Gemini API | AI-powered resume analysis |
| Pydantic | Structured data validation |
| Pytest | Automated testing |
| FastAPI TestClient | API endpoint testing |
| Pytest-cov | Code coverage |
| Python-dotenv | Environment variable management |
| JSON | Structured extraction and evaluation reports |

**LLM Model:** `gemini-3.5-flash-lite`

## 3. Project Structure

```text
Tests and Evaluation/
│
├── app/
│   ├── __init__.py
│   │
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
├── .env
├── .gitignore
├── pytest.ini
├── requirements.txt
└── README.md
```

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

```bash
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

```bash
uvicorn app.main:app --reload
```

Open the API documentation:

```text
http://127.0.0.1:8000/docs
```

Health endpoint:

```text
GET /health
```

Resume analysis endpoint:

```text
POST /analyze
```

The analysis endpoint accepts resume input and a job description and returns the structured analysis and matching information.

## 6. Automated Testing

The project uses pytest to test application functionality, API endpoints, evaluation logic, and prompt behaviour.

### Test scenarios

**Analyzer service tests**

- Successful resume analysis.
- Invalid JSON followed by successful retry.
- Invalid schema followed by successful retry.
- Retry exhaustion.
- Empty resume validation.
- Empty job description validation.
- Missing API key.
- API failure handling.

**API tests**

- Health endpoint.
- Successful analysis.
- Empty resume file.
- Wrong file type.
- Invalid JSON followed by successful retry.
- Empty job description.
- Invalid UTF-8 text file.
- Successful PDF upload.
- Corrupt PDF upload.
- PDF without readable text.
- Analyzer service failure.

**Evaluation tests**

- Golden dataset validation.
- Expected skill validation.
- Skill normalization.
- Precision and recall calculations.
- Missing skill handling.
- Extra skill handling.
- Case-insensitive matching.
- Aggregate evaluation metrics.

**Prompt and evaluation pipeline tests**

- Baseline prompt validation.
- Improved prompt validation.
- Prompt formatting.
- Resume placeholder handling.
- Gemini response validation.
- Duplicate skill removal.
- Retryable and non-retryable error handling.
- Request pacing.
- Evaluation report generation.
- Empty dataset handling.
- Main evaluation pipeline validation.

### Run all tests

```bash
python -m pytest -v
```

### Run the evaluation pipeline tests

```bash
python -m pytest tests/test_run_evaluation.py -v
```

### Run tests with coverage

```bash
python -m pytest --cov=app --cov-report=term-missing --cov-report=html
```

Open the HTML coverage report:

```text
htmlcov/index.html
```

## 7. Test Results

**Verified execution results**

| Test suite | Result |
|---|---:|
| Analyzer tests | 8 passed |
| API tests | 11 passed |
| Evaluation tests | 11 passed |
| Prompt tests | 5 passed |
| Evaluation pipeline tests | 46 passed |
| **Total** | **81 passed** |

Final execution:

```text
81 passed in 1.53s
```

Failed tests: **0**

## 8. Code Coverage Report

The final coverage report was generated using pytest-cov.

| Module | Statements | Missing | Coverage |
|---|---:|---:|---:|
| evaluator.py | 39 | 0 | 100% |
| prompts.py | 2 | 0 | 100% |
| run_evaluation.py | 151 | 1 | 99% |
| main.py | 7 | 0 | 100% |
| routes/analyze.py | 33 | 0 | 100% |
| services/analyzer.py | 54 | 1 | 98% |
| **Total** | **286** | **2** | **99%** |

Only two statements remain uncovered:

- `app/evaluation/run_evaluation.py` – line 661.
- `app/services/analyzer.py` – line 97.

The project achieved **99% overall code coverage**.

## 9. Golden Dataset Evaluation

A golden dataset containing eight sample resumes was created.

Each resume contains:

- Resume text.
- Expected skills.
- Reference information used for evaluation.

The evaluator compares the extracted skills against the expected skills.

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

## 10. Baseline vs Improved Prompt Evaluation

The baseline prompt was compared with an improved prompt using the same eight-resume golden dataset.

The improved prompt introduced clearer extraction instructions and stricter output requirements.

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
- The improved prompt achieved perfect measured extraction metrics on this golden dataset.

The baseline prompt produced one imperfect result for `resume_03`, with precision of 0.8 and recall of 1.0.

The improved prompt achieved precision, recall, and F1-score of 1.0 for all eight resumes.

**Note:** These results represent the observed performance on this eight-resume dataset and should not be interpreted as guaranteed performance on all real-world resumes.

## 11. Consistency Evaluation

The improved prompt was executed twice using the same golden dataset.

| Metric | Improved Run 1 | Improved Run 2 |
|---|---:|---:|
| Precision | 1.000 | 1.000 |
| Recall | 1.000 | 1.000 |
| F1-score | 1.000 | 1.000 |

Average per-resume F1-score difference:

```text
0.0
```

This indicates that both evaluation runs produced identical measured F1-scores for the eight test resumes.

## 12. Evaluation Reports

The evaluation pipeline generates JSON reports in the `outputs/` directory.

| File | Description |
|---|---|
| `evaluation_before.json` | Baseline prompt evaluation results |
| `evaluation_after.json` | Improved prompt evaluation results |

These reports preserve the evaluation results for inspection and comparison.

Run the evaluation pipeline using:

```bash
python -m app.evaluation.run_evaluation
```

This pipeline uses the configured Gemini model and requires a valid API key.

The pytest suite uses mocked responses for automated tests, so running the tests does not require real Gemini API calls.

## 13. Key Learnings

- Writing automated tests for LLM-powered applications.
- Mocking external LLM API responses.
- Testing API validation and error handling.
- Validating structured JSON outputs.
- Implementing retry mechanisms.
- Building a golden dataset for evaluation.
- Measuring extraction quality using precision, recall, and F1-score.
- Comparing baseline and improved prompts.
- Checking consistency across repeated evaluation runs.
- Measuring and improving code coverage.

## 14. Limitations

- The golden dataset contains only eight sample resumes.
- Evaluation metrics may differ with larger or more diverse datasets.
- LLM outputs can vary depending on model behaviour and configuration.
- A perfect score on the current dataset does not establish universal extraction accuracy.
- Gemini API access and quota availability are required for live evaluation.

## 15. Future Improvements

- Expand the golden dataset with more diverse resumes.
- Add additional edge-case and multilingual resume tests.
- Evaluate extraction performance across multiple LLM models.
- Add more detailed field-level evaluation.
- Introduce continuous integration using GitHub Actions.
- Add regression tests for future prompt changes.
- Improve fairness evaluation across different resume formats and candidate backgrounds.

## 16. Author

**Kalyana Sundar**

GitHub: https://github.com/kalyanasundar66

Repository: https://github.com/kalyanasundar66/Week4-Day5-SecondHalf-Task1-Tests-and-Evaluation

---

**Project Status:** Tests completed successfully.

**Final Test Result:** 81 passed.

**Final Code Coverage:** 99%.