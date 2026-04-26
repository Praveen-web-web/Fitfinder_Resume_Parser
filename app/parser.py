# app/parser.py

import docx2txt
import pdfplumber
from .nlp import (
    split_sections,
    extract_skills,
    normalize_text,
)


def extract_text_from_file(file_path):
    # -------- PDF (LAYOUT SAFE) ----------
    if file_path.lower().endswith(".pdf"):
        text = []
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                t = page.extract_text()
                if t:
                    text.append(t)
        full_text = "\n".join(text)
        return normalize_text(full_text)

    # -------- DOCX ----------
    elif file_path.lower().endswith(".docx"):
        raw = docx2txt.process(file_path)
        return normalize_text(raw)

    # -------- TXT ----------
    elif file_path.lower().endswith(".txt"):
        with open(file_path, encoding="utf-8", errors="ignore") as f:
            return normalize_text(f.read())

    else:
        raise ValueError("Unsupported file format")


def parse_resume(text, file_path):
    sections = split_sections(text)
    skills_section = sections.get("skills", [])

    if not skills_section:
        skills_section = text.split("\n")

    return {
        "skills": extract_skills(skills_section),
        "resume_path": file_path,
    }