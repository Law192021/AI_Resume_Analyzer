import json
import statistics
import time
from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
with open("golden_set.json", "r", encoding="utf-8") as file:
    golden_data = json.load(file)
job_description = """
Looking for a developer with Python, SQL, Machine Learning,
Java, AWS, Docker, React and data analysis skills.
"""
def evaluate():
    total_tp = 0
    total_fp = 0
    total_fn = 0
    correct = 0
    score_differences = []
    successful_resumes = 0
    failed_resumes = 0
    for item in golden_data:
        expected = {
            skill.strip().lower()
            for skill in item["expected_skills"]
        }
        scores = []
        extracted = set()
        success = True
        for run in range(2):
            time.sleep(5)
            response = client.post(
                "/analyze",
                data={
                    "job_description": job_description,
                    "resume_text": item["resume"]
                }
            )
            if response.status_code != 200:
                print("Analysis failed:", response.text)
                success = False
                break
            result = response.json()
            skills = {
                skill.strip().lower()
                for skill in result["extracted_skills"]
            }
            if run == 0:
                extracted = skills
            scores.append(float(result["score"]))
        if not success or len(scores) != 2:
            failed_resumes += 1
            continue
        successful_resumes += 1
        tp = len(extracted & expected)
        fp = len(extracted - expected)
        fn = len(expected - extracted)
        total_tp += tp
        total_fp += fp
        total_fn += fn
        if extracted == expected:
            correct += 1
        score_differences.append(
            abs(scores[0] - scores[1])
        )
    precision = (
        total_tp / (total_tp + total_fp)
        if total_tp + total_fp else 0
    )
    recall = (
        total_tp / (total_tp + total_fn)
        if total_tp + total_fn else 0
    )
    accuracy = (
        correct / successful_resumes
        if successful_resumes else 0
    )
    avg_difference = (
        statistics.mean(score_differences)
        if score_differences else 0
    )
    print("\nEVALUATION RESULTS")
    print("------------------")
    print(f"Successful Resumes: {successful_resumes}/{len(golden_data)}")
    print(f"Failed Resumes: {failed_resumes}")
    print(f"Precision: {precision:.2f}")
    print(f"Recall: {recall:.2f}")
    print(f"Extraction Accuracy: {accuracy:.2f}")
    print(f"Average Score Difference: {avg_difference:.2f}")
if __name__ == "__main__":
    evaluate()
