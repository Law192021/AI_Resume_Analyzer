import fitz
from pathlib import Path
folder = Path("resumes")
folder.mkdir(exist_ok=True)
resumes = [
    ("John Smith", "Python, SQL, Machine Learning", "3"),
    ("Sarah Lee", "HTML, CSS, JavaScript, React", "5"),
    ("David Kumar", "Excel, SQL, Data Analysis", "2"),
    ("Emily Wilson", "Java, Python, AWS, Cloud Computing", "7"),
    ("Michael Brown", "Python, Communication", "0"),
    ("Priya Sharma", "Python, SQL, Power BI", "4"),
    ("James Miller", "Java, Spring Boot, MySQL", "3"),
    ("Anita Raj", "Machine Learning, Python, TensorFlow", "2")
]
for i, (name, skills, years) in enumerate(resumes, 1):
    content = f"""
{name}
Professional Resume
Skills: {skills}
Years of Experience: {years}
Education: Bachelor Degree
Profile: Motivated professional with technical
knowledge and problem-solving skills.
Interested in learning new technologies.
"""
    if i <= 4:
        doc = fitz.open()
        page = doc.new_page()
        page.insert_textbox(
            fitz.Rect(50, 50, 550, 750),
            content,
            fontsize=12
        )
        doc.save(folder / f"resume_{i:02}.pdf")
        doc.close()
    else:
        (folder / f"resume_{i:02}.txt").write_text(
            content, encoding="utf-8"
        )
print("8 sample resumes created successfully.")
