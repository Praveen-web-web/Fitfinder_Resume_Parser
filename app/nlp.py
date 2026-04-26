# app/nlp.py

import re
from typing import List, Dict

# -------------------- Normalization --------------------


def normalize_text(text: str):
    # Remove CID garbage
    text = re.sub(r"\(cid:\d+\)", " ", text)

    # Fix broken hyphen newlines
    text = re.sub(r"-\n", "", text)

    # Restore line breaks for parsing
    text = re.sub(r"[•▪●]", "\n• ", text)
    text = re.sub(r"\r", "\n", text)
    text = re.sub(r"\n{2,}", "\n", text)
    text = re.sub(r"[ \t]+", " ", text)
    return text.strip()


# -------------------- Sectionization --------------------

SECTION_MAP = {
    # "summary": [
    #     "summary", "profile", "about", "objective", "professional summary",
    #     "career summary", "personal profile"
    # ],
    "skills": [
        "skills", "technical skills", "professional skills", "core competencies",
        "tech stack", "technologies", "skills & tools", "professional skills:"
    ],
    # "education": [
    #     "education", "qualification", "academics", "academic background",
    #     "academic qualifications", "educational background"
    # ],
    # "projects": [
    #     "projects", "project work", "personal projects", "academic projects",
    #     "selected projects", "key projects"
    # ],
    # "certifications": [
    #     "certifications", "certificates", "courses", "training", "achievements"
    # ],
    # "experience": [
    #     "experience", "work experience", "professional experience",
    #     "employment history", "internship", "internships"
    # ],
}


def split_sections(text: str) -> Dict[str, List[str]]:
    sections: Dict[str, List[str]] = {"header": []}
    current = "header"

    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        low = line.lower()

        found = False
        for key, aliases in SECTION_MAP.items():
            if any(re.search(rf"\b{re.escape(alias)}\b", low) for alias in aliases):
                current = key
                sections.setdefault(current, [])
                found = True
                continue

        if not found:
            sections.setdefault(current, []).append(line)

    return sections


# -------------------- Contact --------------------

# EMAIL = r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+"
# PHONE = r"\b[6-9]\d{9}\b"

# def extract_header(lines):
#     txt = " ".join(lines)
#     name = None
#     for l in lines:
#         if l.strip() and not re.search(r"\b(resume|curriculum vitae|cv)\b", l.lower()):
#             name = l.strip()
#             break
#
#     email = re.search(EMAIL, txt)
#     phone = re.search(PHONE, txt)
#
#     location = None
#     for l in lines:
#         if any(city in l.lower() for city in ["agra", "delhi", "mumbai", "bangalore", "hyderabad"]):
#             location = l
#             break
#
#     return {
#         "name": name,
#         "email": email.group() if email else None,
#         "phone": phone.group() if phone else None,
#         "location": location
#     }

# -------------------- Summary --------------------

# def extract_summary(lines):
#     return " ".join(lines).strip()


# -------------------- Skills --------------------

SKILLS_TAXONOMY = {
    "java": {"java", "core java"},
    "c": {"c"},
    "spring boot": {"spring boot", "spring"},
    "python": {"python", "py"},
    "react": {"react", "reactjs", "react.js", "basic reactjs"},
    "mysql": {"mysql", "maria db", "mongodb"},
    "jwt": {"jwt", "json web token"},
    "docker": {"docker"},
    "kubernetes": {"kubernetes", "k8s"},
    "git": {"git", "github"},
    "html": {"html", "html5"},
    "css": {"css", "css3"},
    "javascript": {"javascript", "js"},
    "rest apis": {"rest apis", "rest", "restful apis"},
    "jdbc": {"jdbc"},
    "intellij idea": {"intellij", "intellij idea"},
    "vs code": {"vscode", "visual studio code", "vs code"},
    "postman": {"postman"},
    "oop": {"oop", "object oriented programming"},
    "dsa": {"dsa", "data structures", "data structures and algorithms"},
    "collections framework": {"collections framework", "collections"},
}


def _normalize_skill_token(token: str) -> str:
    token = token.lower().strip()
    token = re.sub(r"\(.*?\)", "", token)  # remove parentheses content
    token = re.sub(r"\bbasic\b", "", token)  # remove 'basic'
    token = token.strip()
    return token


def extract_skills(lines: List[str]) -> List[str]:
    found = set()
    for l in lines:
        if ":" in l:
            l = l.split(":", 1)[1]
        tokens = re.split(r"[,\|/•\-]", l)
        for t in tokens:
            t = _normalize_skill_token(t)
            if not t:
                continue

            if re.match(r"^\d+$",t):
                continue

            if len(t.split()) > 3:
                continue

            if len(t) <= 2:
                continue

            for canon, aliases in SKILLS_TAXONOMY.items():
                if t in aliases:
                    found.add(canon)
                    break

    return sorted(found)


# # -------------------- Education --------------------
#
# DEGREE_PATTERNS = r"(b\.?tech|bachelor|master|m\.?tech|b\.?e\.?|m\.?e\.?|bsc|msc|phd|diploma|intermediate|high school|12th|10th)"
# DATE_PATTERNS = r"(19|20)\d{2}"
#
# def clean_text(t):
#     return re.sub(r"^[•\-\.\s]+", "", t).strip()
#
# def extract_education(lines):
#     edu = []
#     buffer = []
#
#     for l in lines:
#         line = l.strip()
#         if not line:
#             continue
#
#         # Start new block if line looks like a degree
#         if re.search(DEGREE_PATTERNS, line.lower()):
#             if buffer:
#                 parsed = parse_edu(buffer)
#                 if parsed: edu.append(parsed)
#                 buffer = []
#         buffer.append(line)
#
#         # End block if line contains year or grade
#         if re.search(DATE_PATTERNS, line) or "%" in line or "cgpa" in line.lower():
#             if buffer:
#                 parsed = parse_edu(buffer)
#                 if parsed: edu.append(parsed)
#                 buffer = []
#
#     if buffer:
#         parsed = parse_edu(buffer)
#         if parsed: edu.append(parsed)
#
#     return edu
#
# def parse_edu(block):
#     txt = " ".join(block)
#
#     # Graduation year/date
#     date_match = re.search(DATE_PATTERNS, txt, re.I)
#     graduation_date = date_match.group(0) if date_match else None
#
#     # Percentage or CGPA
#     perc = re.search(r"(\d{1,2}\.\d+|\d{2,3})\s*%|cgpa\s*[:\-]?\s*(\d+(\.\d+)?)", txt.lower())
#     percentage = None
#     if perc:
#         for g in perc.groups():
#             if g and g.replace(".", "", 1).isdigit():
#                 percentage = g
#                 break
#
#     # Institution + location
#     institution, location = None, None
#     candidate = block[1].strip() if len(block) > 1 else block[-1].strip()
#     candidate = clean_text(candidate)
#
#     if "," in candidate:
#         parts = [p.strip() for p in candidate.split(",", 1)]
#         institution = parts[0]
#         location = parts[1] if len(parts) > 1 else None
#     else:
#         institution = candidate
#
#     # Fallback regex for trailing location
#     if not location:
#         loc_match = re.search(r",\s*([^,()]+)$", txt)
#         if loc_match:
#             location = loc_match.group(1).strip()
#
#     # Field of study
#     field = None
#     m_field = re.search(r"in\s+([A-Za-z0-9&\-\., ]+)", txt)
#     if m_field:
#         field = m_field.group(1).strip()
#
#     level = clean_text(block[0]) if block else None
#
#     # Skip if no meaningful data
#     if not any([level, institution, graduation_date]):
#         return None
#
#     return {
#         "level": level,
#         "field": field,
#         "institution": institution,
#         "location": location,
#         "graduation_date": graduation_date,
#         "percentage": percentage
#     }
#
# # -------------------- Projects --------------------
#
# def extract_projects(lines):
#     projects = []
#     for l in lines:
#         line = l.strip()
#         if len(line) < 10:
#             continue
#         # Skip lines that look like education
#         if re.search(DEGREE_PATTERNS, line.lower()) or re.search(DATE_PATTERNS, line):
#             continue
#         projects.append({"title": line, "description": ""})
#     return projects
#
#
# # -------------------- Certifications --------------------
#
#
# def extract_certifications(lines):
#     return [l.strip() for l in lines if l.strip()]
