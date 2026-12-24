# Resume Analyzer API

## Purpose

An AI-powered API that analyzes resumes against job descriptions and extracts candidate details, matched skills, missing skills, match score, and reasoning.

## Architecture

- **FastAPI** – Creates API endpoints.
- **Google Gemini** – Analyzes resume content.
- **Pydantic** – Validates structured output.
- **Pytest** – Tests API functionality.

## Project Setup

Install the required packages:

```bash
pip install -r requirements.txt
```

Create a `.env` file in the project folder and add your Gemini API key:

```env
GEMINI_API_KEY=your_api_key_here
```

Create a `.env.example` file as a reference:

```env
GEMINI_API_KEY=your_api_key_here
```

Never upload your actual `.env` file or API key to GitHub.

## Run the Application

Start the FastAPI server:

```bash
uvicorn app:app --reload
```

Open Swagger documentation in your browser:

```text
http://127.0.0.1:8000/docs
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Check API status |
| POST | `/analyze` | Analyze a single resume |
| POST | `/analyze-batch` | Analyze multiple resumes |

## Example cURL

The `/analyze` endpoint accepts multipart form data.

```bash
curl.exe -X POST "http://127.0.0.1:8000/analyze" \
  -F "job_description=Looking for a Python developer with Python, SQL and Machine Learning skills" \
  -F "resume_text=John Smith. Python developer with 3 years of experience in Python, SQL and Machine Learning."
```

### Sample Successful Response

```json
{
  "candidate_name": "John Smith",
  "score": 100,
  "extracted_skills": [
    "Python",
    "SQL",
    "Machine Learning"
  ],
  "matched_skills": [
    "Python",
    "SQL",
    "Machine Learning"
  ],
  "missing_skills": [],
  "reasoning": "The candidate possesses all the required skills specified in the job description.",
  "token_usage": {
    "input_tokens": 332,
    "output_tokens": 106,
    "total_tokens": 438
  },
  "estimated_cost": 0.0,
  "request_id": "sample-request-id"
}
```

## Testing

Run the test cases:

```bash
pytest -v
```

Check test coverage:

```bash
pytest --cov=app --cov-report=term-missing
```

Run the evaluation script:

```bash
python evaluate.py
```

## Limitations

- AI may produce incorrect or incomplete results.
- Resume formatting can affect skill extraction.
- Match scores are estimates and do not guarantee candidate suitability.
- Human review is required before making hiring decisions.
- Results depend on the availability of the Gemini API service.

## Fairness Note

The system evaluates