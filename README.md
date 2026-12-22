# Task 1 # AI Resume Analyzer - Resume Input Handling

## Features
- Supports PDF and TXT resumes.
- Extracts text using PyMuPDF.
- Cleans extra spaces and page numbers.
- Handles empty and scanned PDFs.
- Reports character and token counts.
- Uses 8 dummy sample resumes.

## Files
- read_resume.py
- create_samples.py
- resumes/

## Run
pip install pymupdf
python create_samples.py
python read_resume.py

## Token Counting
Tokens are approximately counted using whitespace-separated words.

# Task 3 – Validation and Retry

## Objective
Validate extracted resume data using Pydantic and retry when validation fails.

## Implementation
- Created a Pydantic model named `ResumeData`.
- Validated LLM output using `model_validate_json()`.
- Added validation constraints for skills and years of experience.
- Implemented a maximum of 3 retry attempts.
- Sent validation errors back to the model.
- Logged every attempt with token usage.
- Returned a failure result after 3 unsuccessful attempts.

## Test Results

| Test Resume | Attempts | Result |
|---|---:|---|
| Empty Resume | 3 | Failed as expected |
| Messy Resume | 3 | Failed as expected |

## Conclusion
Validation and retry logic successfully rejected invalid resume data. Token usage and validation errors were recorded for every attempt.
