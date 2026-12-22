import json
import csv
import ollama
from pathlib import Path

BASE_DIR = Path(__file__).parent
RESUME_DIR = BASE_DIR.parent / "Task_2_Resume_Extraction" / "outputs"
JD_DIR = BASE_DIR / "job_descriptions"
RESULT_DIR = BASE_DIR / "matching_results"
RESULT_DIR.mkdir(exist_ok=True)

MODEL = "llama3.2:3b"

with open(BASE_DIR / "prompts" / "job_matching_v1.txt", encoding="utf-8") as f:
    PROMPT = f.read()


def match_resume(resume, job_description):
    messages = [
        {"role": "system", "content": PROMPT},
        {
            "role": "user",
            "content": (
                "Resume:\n" + json.dumps(resume) +
                "\n\nJob Description:\n" + job_description
            )
        }
    ]

    response = ollama.chat(
        model=MODEL,
        messages=messages,
        format="json",
        options={"temperature": 0}
    )

    return json.loads(response["message"]["content"])


def normalize_result(result):
    result["match_score"] = max(
        0, min(100, int(result["match_score"]))
    )
    result["matched_skills"] = sorted(
        set(result["matched_skills"])
    )
    result["missing_skills"] = sorted(
        set(result["missing_skills"])
    )
    return result


all_results = []

job_files = [
    "python_developer.txt",
    "data_analyst.txt"
]

resume_files = sorted(RESUME_DIR.glob("resume_*.json"))

for job_file in job_files:
    job_name = Path(job_file).stem

    with open(JD_DIR / job_file, encoding="utf-8") as f:
        job_description = f.read()

    print(f"\nProcessing Job: {job_name}")
    job_results = []

    for resume_file in resume_files:
        with open(resume_file, encoding="utf-8") as f:
            resume = json.load(f)

        print(f"Matching: {resume_file.name}")

        first = normalize_result(
            match_resume(resume, job_description)
        )

        second = normalize_result(
            match_resume(resume, job_description)
        )

        result = {
            "resume": resume_file.name,
            "job": job_name,
            "match_score": first["match_score"],
            "matched_skills": first["matched_skills"],
            "missing_skills": first["missing_skills"],
            "reasoning": first["reasoning"],
            "second_score": second["match_score"],
            "consistent": (
                first["match_score"] == second["match_score"]
                and set(first["matched_skills"]) == set(second["matched_skills"])
                and set(first["missing_skills"]) == set(second["missing_skills"])
            )
        }

        job_results.append(result)
        all_results.append(result)

    job_results.sort(
        key=lambda x: x["match_score"],
        reverse=True
    )

    ranking_file = RESULT_DIR / f"{job_name}_ranking.json"

    with open(ranking_file, "w", encoding="utf-8") as f:
        json.dump(job_results, f, indent=4)

    print(f"\nRanking saved: {ranking_file.name}")


csv_file = RESULT_DIR / "all_rankings.csv"

with open(csv_file, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(
        f,
        fieldnames=[
            "resume", "job", "match_score",
            "matched_skills", "missing_skills",
            "reasoning", "second_score", "consistent"
        ]
    )

    writer.writeheader()

    for result in all_results:
        row = result.copy()
        row["matched_skills"] = ", ".join(row["matched_skills"])
        row["missing_skills"] = ", ".join(row["missing_skills"])
        writer.writerow(row)


print("\nMatching completed.")
print(f"Total comparisons: {len(all_results)}")
print(f"Results saved in: {RESULT_DIR}")