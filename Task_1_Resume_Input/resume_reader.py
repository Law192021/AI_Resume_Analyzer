import pymupdf
import re
from pathlib import Path


def clean_text(text):
    lines = text.splitlines()
    cleaned_lines = []

    for line in lines:
        line = line.strip()

        if not line:
            continue

        if re.match(r"^(page\s*)?\d+(\s*of\s*\d+)?$", line, re.I):
            continue

        if line.lower() in ["resume", "curriculum vitae"]:
            continue

        cleaned_lines.append(line)

    text = " ".join(cleaned_lines)
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def read_resume(path):
    path = Path(path)

    if not path.exists():
        raise FileNotFoundError("File not found")

    if path.suffix.lower() == ".pdf":
        doc = pymupdf.open(path)
        text = ""

        for page in doc:
            text += page.get_text() + "\n"

        doc.close()

        if not text.strip():
            raise ValueError("Error - no text found (scanned or empty PDF)")

    elif path.suffix.lower() == ".txt":
        text = path.read_text(encoding="utf-8")

    else:
        raise ValueError("Unsupported file format")

    text = clean_text(text)

    if not text:
        raise ValueError("Error - resume is empty")

    return text


BASE_DIR = Path(__file__).parent
folder = BASE_DIR / "resumes"

for file in sorted(folder.iterdir()):
    if file.suffix.lower() not in [".pdf", ".txt"]:
        continue

    try:
        text = read_resume(file)
        characters = len(text)
        tokens = len(text.split())

        print(
            f"{file.name}: {characters} characters, "
            f"{tokens} tokens"
        )

    except (ValueError, FileNotFoundError) as error:
        print(f"{file.name}: {error}")