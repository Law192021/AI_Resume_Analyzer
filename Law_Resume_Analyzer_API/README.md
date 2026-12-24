# Resume Analyzer API

## Purpose
An AI-powered API that analyzes resumes against job descriptions and extracts candidate details, matched skills, missing skills, score, and reasoning.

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

Create a `.env` file in the project folder:

```env
GEMINI_API_KEY=your_api_key_here
```

For reference, create `.env.example`:

```env
GEMINI_API_KEY=your_api_key_here
```

Never upload your actual `.env` file or API key to GitHub.

## Run the Application

```bash
uvicorn app:app --reload
```

Open Swagger documentation:

```text
http://127.0.0.1:8000/docs
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Check API status |
| POST | `/analyze` | Analyze one resume |
| POST | `/analyze-batch` | Analyze multiple resumes |

## Example cURL

```bash
curl -X POST "http://127.0.0.1:8000/analyze" -H "Content-Type: application/json" -d "{\"resume_text\":\"Python developer with 3 years of experience in Python, SQL and Machine Learning.\",\"job_description\":\"Looking for a Python developer with Python, SQL and Machine Learning skills.\"}"
```

## Testing

Run tests:

```bash
pytest -v
```

Check test coverage:

```bash
pytest --cov=app --cov-report=term-missing
```

## Limitations
- AI may produce incorrect or incomplete results.
- Resume formatting can affect extraction.
- Scores are estimates and do not guarantee candidate suitability.
- Human review is required before making hiring decisions.

## Fairness Note
The system evaluates candidates based on job-related skills and qualifications. Protected characteristics should not influence candidate scores. Human review is important to identify and reduce potential bias.