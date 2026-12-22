# AI Resume Analyzer - Resume Input Handling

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
