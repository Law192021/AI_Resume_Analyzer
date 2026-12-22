# AI Resume Analyzer

## Project Structure

```text
AI_Resume_Analyzer/
├── Task_1_Resume_Input/
│   ├── create_samples.py
│   ├── resume_reader.py
│   └── resumes/
├── Task_2_Resume_Extraction/
│   ├── extract_resumes.py
│   ├── schema.json
│   ├── prompts/
│   ├── outputs/
│   └── manual_verification.md
├── Task_3_Validation_Retry/
│   ├── validation_retry.py
│   ├── test_resumes/
│   └── logs/
├── Task_4_Job_Matching/
│   ├── job_matching.py
│   ├── job_descriptions/
│   ├── prompts/
│   ├── matching_results/
│   └── fairness_note.md
├── README.md
└── requirements.txt
```

## Task 1 - Resume Input Handling

- Supports PDF and TXT resumes.
- Extracts text using PyMuPDF.
- Cleans extra spaces and page numbers.
- Handles empty and scanned PDFs.
- Reports character and token counts.
- Uses 8 sample resumes.

## Task 2 - Resume Extraction

- Created JSON schema for resume information.
- Extracts candidate name, skills, experience, education, strengths and gaps.
- Used Ollama `llama3.2:3b`.
- Enabled JSON mode with temperature 0.
- Processed all 8 resumes.

### Manual Verification
- Checked 3 resumes.
- Fields checked: 18.
- Errors: 0.

## Task 3 - Validation and Retry

- Created Pydantic model `ResumeData`.
- Used `model_validate_json()`.
- Implemented maximum 3 retry attempts.
- Logged validation errors and token usage.

### Test Results

| Test Resume | Attempts | Result |
|---|---:|---|
| Empty Resume | 3 | Failed as expected |
| Messy Resume | 3 | Failed as expected |

## Task 4 - Job Description Matching

- Created Python Developer and Data Analyst job descriptions.
- Compared all 8 resumes against both jobs.
- Generated match scores from 0 to 100.
- Identified matched and missing skills.
- Generated candidate rankings.
- Repeated comparisons twice at temperature 0.

### Consistency Results

| Job | Consistent | Total |
|---|---:|---:|
| Python Developer | 7 | 8 |
| Data Analyst | 8 | 8 |
| Total | 15 | 16 |

One Python Developer comparison showed a score difference (40 and 60).

### Output Files
- `python_developer_ranking.json`
- `data_analyst_ranking.json`
- `all_rankings.csv`

## Fairness Note

1. Automated scores should support hiring decisions, not replace human judgment.
2. Scores may be affected by incomplete resumes or extraction errors.
3. Evaluation should focus on job-related skills and experience without discrimination.
4. Human reviewers should verify qualifications before shortlisting.

## Technologies Used

- Python
- PyMuPDF
- Ollama
- Pydantic
- JSON
- CSV
- Git and GitHub

## Conclusion

The project handles resume input, structured extraction, validation and job description matching to generate candidate rankings. Human review is recommended before hiring decisions.

## How to Run

Install dependencies:

```bash
pip install -r requirements.txt
```

Run Task 1:

```bash
cd Task_1_Resume_Input
python create_samples.py
python resume_reader.py
```

Run Task 2:

```bash
cd ../Task_2_Resume_Extraction
python extract_resumes.py
```

Run Task 3:

```bash
cd ../Task_3_Validation_Retry
python validation_retry.py
```

Run Task 4:

```bash
cd ../Task_4_Job_Matching
python job_matching.py
```