import json
import ollama
from pathlib import Path
from pypdf import PdfReader

BASE_DIR = Path(__file__).parent
RESUME_DIR = BASE_DIR.parent / "Task_1_Resume_Input" / "resumes"
OUTPUT_DIR = BASE_DIR / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

MODEL = "llama3.2:3b"

with open(BASE_DIR / "schema.json", "r", encoding="utf-8") as f:
    schema = json.load(f)

with open(BASE_DIR / "prompts" / "v1.txt", "r", encoding="utf-8") as f:
    system_prompt = f.read()


def read_resume(file_path):
    if file_path.suffix.lower() == ".pdf":
        reader = PdfReader(file_path)
        return "\n".join(
            page.extract_text() or "" for page in reader.pages
        )

    return file_path.read_text(encoding="utf-8", errors="replace")


resume_files = sorted(
    file for file in (
        list(RESUME_DIR.glob("*.pdf")) +
        list(RESUME_DIR.glob("*.txt"))
    )
    if file.name != "scanned.pdf"
)

for resume_file in resume_files:
    try:
        resume_text = read_resume(resume_file)

        response = ollama.chat(
            model=MODEL,
            messages=[
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": resume_text
                }
            ],
            format=schema,
            options={"temperature": 0}
        )

        result = json.loads(response["message"]["content"])

        output_file = OUTPUT_DIR / f"{resume_file.stem}.json"

        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=4, ensure_ascii=False)

        print(f"{resume_file.name}: Extraction successful")

    except Exception as e:
        print(f"{resume_file.name}: Error - {e}")

print("\nExtraction completed.")