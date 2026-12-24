import os
import json
import uuid
import asyncio
import logging
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Request
from dotenv import load_dotenv
from google import genai
from google.genai import types
load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = os.getenv("MODEL_NAME", "gemini-3.5-flash-lite")
client = None
if API_KEY:
    client = genai.Client(
        api_key=API_KEY,
        http_options=types.HttpOptions(timeout=30000)
    )
app = FastAPI(title="Resume Analyzer API")
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
MAX_FILE_SIZE = 5 * 1024 * 1024
MAX_RESUME_TOKENS = 8000
ALLOWED_TYPES = ["application/pdf", "text/plain"]
MAX_RETRIES = 2
@app.middleware("http")
async def request_logging(request: Request, call_next):
    request_id = str(uuid.uuid4())
    request.state.request_id = request_id
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    logger.info(
        "Request ID: %s | Path: %s | Status: %s",
        request_id,
        request.url.path,
        response.status_code
    )
    return response
@app.get("/health")
def health():
    return {"status": "healthy"}
@app.post("/analyze")
async def analyze(
    request: Request,
    job_description: str = Form(...),
    resume_text: str = Form(None),
    resume_file: UploadFile | None = File(default=None)
):
    request_id = request.state.request_id
    if not job_description.strip():
        raise HTTPException(400, "Job description cannot be empty")
    if not resume_text and not resume_file:
        raise HTTPException(400, "Upload a resume or provide resume text")
    if resume_file:
        if resume_file.content_type not in ALLOWED_TYPES:
            raise HTTPException(415, "Only PDF and TXT files are allowed")
        content = await resume_file.read(MAX_FILE_SIZE + 1)
        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(413, "File size must be below 5 MB")
        if resume_file.content_type == "application/pdf":
            try:
                import fitz
                document = fitz.open(
                    stream=content,
                    filetype="pdf"
                )
                resume_text = "\n".join(
                    page.get_text() for page in document
                )
                document.close()
            except Exception:
                raise HTTPException(400, "Invalid PDF file")
        else:
            try:
                resume_text = content.decode("utf-8")
            except UnicodeDecodeError:
                raise HTTPException(400, "Invalid text file")
    if not resume_text or not resume_text.strip():
        raise HTTPException(400, "Resume content is empty")
    if client is None:
      raise HTTPException(
        503,
        "AI service is not configured"
    )
    try:
        token_result = await asyncio.wait_for(
            asyncio.to_thread(
                client.models.count_tokens,
                model=MODEL_NAME,
                contents=resume_text
            ),
            timeout=60
        )
        resume_tokens = token_result.total_tokens
    except asyncio.TimeoutError:
        logger.error("Request ID: %s | Token counting timeout", request_id)
        raise HTTPException(503, "Resume validation timed out. Please try again.")
    except Exception:
        logger.error("Request ID: %s | Token counting failed", request_id)
        raise HTTPException(503, "Unable to validate resume. Please try again.")
    if resume_tokens > MAX_RESUME_TOKENS:
        raise HTTPException(
            413,
            f"Resume exceeds the {MAX_RESUME_TOKENS} token limit"
        )
    prompt = f"""
    You are a precise resume skill extraction system.

    Your task is to extract skills explicitly stated in the resume.

    STRICT EXTRACTION RULES:
    1. Extract every technical and professional skill explicitly
       mentioned in the resume.
    2. Include programming languages, frameworks, databases,
       cloud platforms, tools, and professional skills.
    3. Do not infer skills from job titles, experience, or context.
    4. Never add related skills that are not explicitly mentioned.
    5. Preserve the standard skill name and avoid duplicates.
    6. Treat equivalent capitalization as the same skill.
    7. Do not confuse job description skills with resume skills.
    8. Extracted_skills must contain ONLY skills from the resume.
    9. Compare extracted skills with the job description separately.
    10. Calculate the candidate score consistently from the
        percentage of job-required skills matched.
    11. Return only valid JSON in the required format.

    Required JSON format:
    {{
        "candidate_name": "Candidate name",
        "score": 85,
        "extracted_skills": ["Python", "SQL"],
        "matched_skills": ["Python"],
        "missing_skills": ["AWS"],
        "reasoning": "Brief explanation"
    }}
    Resume:
    {resume_text}
    Job Description:
    {job_description}
    """
    for attempt in range(MAX_RETRIES):
        try:
            response = await asyncio.wait_for(
                asyncio.to_thread(
                    client.models.generate_content,
                    model=MODEL_NAME,
                    contents=prompt,
                    config={
                        "response_mime_type": "application/json"
                    }
                ),
                timeout=35
            )
            try:
                result = json.loads(response.text)
            except (json.JSONDecodeError, TypeError):
                if attempt < MAX_RETRIES - 1:
                    logger.warning(
                        "Request ID: %s | Invalid JSON. Retrying.",
                        request_id
                    )
                    await asyncio.sleep(1)
                    continue
                raise HTTPException(
                    502,
                    "AI returned an invalid response. Please try again."
                )
            usage = response.usage_metadata
            input_tokens = usage.prompt_token_count or 0 if usage else 0
            output_tokens = usage.candidates_token_count or 0 if usage else 0
            logger.info(
                "Request ID: %s | Resume analysis successful",
                request_id
            )
            return {
                **result,
                "token_usage": {
                    "input_tokens": input_tokens,
                    "output_tokens": output_tokens,
                    "total_tokens": input_tokens + output_tokens
                },
                "estimated_cost": 0.0,
                "request_id": request_id
            }
        except HTTPException:
            raise
        except asyncio.TimeoutError:
            if attempt < MAX_RETRIES - 1:
                logger.warning(
                    "Request ID: %s | LLM timeout. Retrying.",
                    request_id
                )
                await asyncio.sleep(1)
                continue
            logger.error("Request ID: %s | LLM timeout", request_id)
            raise HTTPException(
                503,
                "AI service timed out. Please try again later."
            )
        except Exception as e:
            error_code = getattr(e, "code", None)
            error_message = str(e).lower()
            if error_code == 429 or "429" in error_message or "rate" in error_message:
                logger.error("Request ID: %s | Rate limit reached", request_id)
                raise HTTPException(
                    503,
                    "AI service is busy. Please try again later."
                )
            if attempt < MAX_RETRIES - 1:
                logger.warning(
                    "Request ID: %s | LLM error. Retrying.",
                    request_id
                )
                await asyncio.sleep(1)
                continue
            logger.error(
                "Request ID: %s | LLM request failed: %s",
                request_id,
                type(e).__name__
            )
            raise HTTPException(
                502,
                "Resume analysis failed. Please try again."
            )
        # Batch processing concurrency limit
semaphore = asyncio.Semaphore(3)
@app.post("/analyze-batch")
async def analyze_batch(
    request: Request,
    job_description: str = Form(...),
    resumes: list[UploadFile] = File(...)
):
    if not job_description.strip():
        raise HTTPException(400, "Job description cannot be empty")
    if not resumes:
        raise HTTPException(400, "Upload at least one resume")
    if len(resumes) > 10:
        raise HTTPException(400, "Maximum 10 resumes allowed")
    async def process_resume(resume):
        async with semaphore:
            try:
                result = await analyze(
                    request,
                    job_description,
                    None,
                    resume
                )
                return {
                    "filename": resume.filename,
                    "status_code": 200,
                    "result": result
                }
            except HTTPException as e:
                return {
                    "filename": resume.filename,
                    "status_code": e.status_code,
                    "error": e.detail
                }
            except Exception:
                return {
                    "filename": resume.filename,
                    "status_code": 502,
                    "error": "Resume analysis failed"
                }
    results = await asyncio.gather(
        *(process_resume(resume) for resume in resumes)
    )
    return {
        "total_resumes": len(resumes),
        "successful": sum(
            1 for item in results if item["status_code"] == 200
        ),
        "failed": sum(
            1 for item in results if item["status_code"] != 200
        ),
        "results": results
    }
