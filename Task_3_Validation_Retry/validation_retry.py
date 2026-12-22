
import json
import re
import ollama
from pathlib import Path
from pydantic import BaseModel, Field, ValidationError


class ResumeData(BaseModel):
    candidate_name: str | None = None
    skills: list[str] = Field(min_length=1)
    years_of_experience: int = Field(ge=0, le=50)
    education: list[str] = Field(default_factory=list)
    strengths: list[str] = Field(default_factory=list)
    gaps: list[str] = Field(default_factory=list)


MODEL = "llama3.2:3b"

BASE_DIR = Path(__file__).parent
LOG_DIR = BASE_DIR / "logs"
TEST_DIR = BASE_DIR / "test_resumes"

LOG_DIR.mkdir(exist_ok=True)

SYSTEM_PROMPT = """
You are an expert resume extraction assistant.

Extract information from the given resume.
Return valid JSON only.

Rules:
- Never invent or assume facts.
- Extract only information present in the resume.
- Skills must contain at least one explicitly mentioned skill.
- Years of experience must be between 0 and 50.
- Extract the exact experience value.
- Never change an experience value to fit validation limits.
- Do not guess missing information.
- If the resume is empty, return empty skills.
- Use null for missing candidate name.
- Use empty arrays for missing list information.
- Follow the JSON schema exactly.
"""


def extract_resume(resume_text):

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": resume_text}
    ]

    logs = []

    for attempt in range(1, 4):

        response = ollama.chat(
            model=MODEL,
            messages=messages,
            format=ResumeData.model_json_schema(),
            options={"temperature": 0}
        )

        raw_output = response["message"]["content"]

        prompt_tokens = response.get("prompt_eval_count", 0)
        completion_tokens = response.get("eval_count", 0)

        try:
            if not resume_text.strip():
                raise ValueError(
                    "Resume is empty. No information can be extracted."
                )

            result = ResumeData.model_validate_json(raw_output)

            match = re.search(
                r"(?:Years? of Experience|Experience)\s*:\s*(\d+)",
                resume_text,
                re.IGNORECASE
            )

            if match:
                original_years = int(match.group(1))

                if result.years_of_experience != original_years:
                    raise ValueError(
                        f"Experience mismatch: original resume says "
                        f"{original_years}, but extracted value is "
                        f"{result.years_of_experience}."
                    )

            logs.append({
                "attempt": attempt,
                "status": "success",
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
                "total_tokens": prompt_tokens + completion_tokens
            })

            print(f"Attempt {attempt}: success")

            return {
                "success": True,
                "data": result.model_dump(),
                "attempts": logs
            }

        except (ValidationError, ValueError) as error:

            error_message = str(error)

            logs.append({
                "attempt": attempt,
                "status": "validation error",
                "error": error_message,
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
                "total_tokens": prompt_tokens + completion_tokens
            })

            print(f"Attempt {attempt}: validation error")

            messages.append({
                "role": "assistant",
                "content": raw_output
            })

            messages.append({
                "role": "user",
                "content": (
                    f"Validation failed:\n{error_message}\n"
                    "Correct the JSON using only facts from the resume. "
                    "Never invent or change information. "
                    "Return valid JSON only."
                )
            })

    print("Extraction failed after 3 attempts.")

    return {
        "success": False,
        "error": "Validation failed after 3 attempts",
        "attempts": logs
    }


def save_log(filename, result):

    log_file = LOG_DIR / f"{filename}.json"

    with open(log_file, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=4, ensure_ascii=False)


if __name__ == "__main__":

    for file in sorted(TEST_DIR.glob("*.txt")):

        print(f"\nProcessing: {file.name}")

        resume_text = file.read_text(encoding="utf-8")

        result = extract_resume(resume_text)

        save_log(file.stem, result)

        print(f"Result: {result['success']}")

print("\nProcessing completed.")
