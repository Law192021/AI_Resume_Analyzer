import asyncio
from types import SimpleNamespace
from fastapi.testclient import TestClient
import app as app_module
client = TestClient(app_module.app)
class MockModels:
    def __init__(self, responses):
        self.responses = responses
        self.call_count = 0
    def count_tokens(self, **kwargs):
        return SimpleNamespace(total_tokens=10)
    def generate_content(self, **kwargs):
        response = self.responses[self.call_count]
        self.call_count += 1
        return SimpleNamespace(
            text=response,
            usage_metadata=SimpleNamespace(
                prompt_token_count=100,
                candidates_token_count=50
            )
        )
class MockClient:
    def __init__(self, responses):
        self.models = MockModels(responses)
def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}
def test_analyze_success(monkeypatch):
    result = '{"candidate_name":"John","score":90,"matched_skills":["Python"],"missing_skills":[],"reasoning":"Good match"}'
    monkeypatch.setattr(
        app_module,
        "client",
        MockClient([result])
    )
    response = client.post(
        "/analyze",
        data={
            "job_description": "Python Developer",
            "resume_text": "John has Python skills"
        }
    )
    assert response.status_code == 200
    assert response.json()["score"] == 90
    assert response.json()["matched_skills"] == ["Python"]
def test_invalid_json_then_success(monkeypatch):
    result = '{"candidate_name":"John","score":90,"matched_skills":["Python"],"missing_skills":[],"reasoning":"Good match"}'
    monkeypatch.setattr(
        app_module,
        "client",
        MockClient(["Invalid JSON", result])
    )
    async def no_sleep(seconds):
        pass
    monkeypatch.setattr(app_module.asyncio, "sleep", no_sleep)
    response = client.post(
        "/analyze",
        data={
            "job_description": "Python Developer",
            "resume_text": "John knows Python"
        }
    )
    assert response.status_code == 200
    assert response.json()["candidate_name"] == "John"
def test_empty_file():
    response = client.post(
        "/analyze",
        data={"job_description": "Python Developer"},
        files={
            "resume_file": (
                "empty.txt",
                b"",
                "text/plain"
            )
        }
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "Resume content is empty"
def test_wrong_file_type():
    response = client.post(
        "/analyze",
        data={"job_description": "Python Developer"},
        files={
            "resume_file": (
                "resume.docx",
                b"sample resume",
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            )
        }
    )
    assert response.status_code == 415
def test_batch_empty_resumes():
    response = client.post(
        "/analyze-batch",
        data={"job_description": "Python Developer"}
    )
    assert response.status_code == 422
def test_ai_service_unavailable(monkeypatch):
    monkeypatch.setattr(app_module, "client", None)
    response = client.post(
        "/analyze",
        data={
            "job_description": "Python Developer",
            "resume_text": "John has Python skills"
        }
    )
    assert response.status_code == 503
    assert response.json()["detail"] == "AI service is not configured"
def test_batch_success(monkeypatch):
    result = '{"candidate_name":"John","score":90,"extracted_skills":["Python"],"matched_skills":["Python"],"missing_skills":[],"reasoning":"Good match"}'
    monkeypatch.setattr(
        app_module,
        "client",
        MockClient([result])
    )
    response = client.post(
        "/analyze-batch",
        data={"job_description": "Python Developer"},
        files=[
            (
                "resumes",
                (
                    "resume.txt",
                    b"John has Python skills",
                    "text/plain"
                )
            )
        ]
    )
    assert response.status_code == 200
    assert response.json()["total_resumes"] == 1
    assert response.json()["successful"] == 1
    assert response.json()["failed"] == 0
def test_file_size_limit():
    content = b"A" * (5 * 1024 * 1024 + 1)
    response = client.post(
        "/analyze",
        data={"job_description": "Python Developer"},
        files={
            "resume_file": (
                "large.txt",
                content,
                "text/plain"
            )
        }
    )
    assert response.status_code == 413
    assert response.json()["detail"] == "File size must be below 5 MB"
def test_invalid_pdf():
    response = client.post(
        "/analyze",
        data={
            "job_description": "Python Developer"
        },
        files={
            "resume_file": (
                "invalid.pdf",
                b"This is not a valid PDF",
                "application/pdf"
            )
        }
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid PDF file"
def test_resume_token_limit(monkeypatch):
    mock_client = MockClient([])
    monkeypatch.setattr(
        app_module,
        "client",
        mock_client
    )
    monkeypatch.setattr(
        mock_client.models,
        "count_tokens",
        lambda **kwargs: SimpleNamespace(total_tokens=8001)
    )
    response = client.post(
        "/analyze",
        data={
            "job_description": "Python Developer",
            "resume_text": "John has Python skills"
        }
    )
    assert response.status_code == 413
    assert response.json()["detail"] == "Resume exceeds the 8000 token limit"
def test_token_count_failure(monkeypatch):
    mock_client = MockClient([])
    def fail_count_tokens(**kwargs):
        raise Exception("Token counting failed")
    monkeypatch.setattr(
        app_module,
        "client",
        mock_client
    )
    monkeypatch.setattr(
        mock_client.models,
        "count_tokens",
        fail_count_tokens
    )
    response = client.post(
        "/analyze",
        data={
            "job_description": "Python Developer",
            "resume_text": "John has Python skills"
        }
    )
    assert response.status_code == 503
    assert response.json()["detail"] == "Unable to validate resume. Please try again."
def test_empty_job_description():
    response = client.post(
        "/analyze",
        data={
            "job_description": "",
            "resume_text": "John has Python skills"
        }
    )
    assert response.status_code == 400