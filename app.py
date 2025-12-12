from flask import Flask, request, jsonify
import re

app = Flask(__name__)

@app.route("/health", methods=["GET"])
def health_check():
    return jsonify({"status": "ok", "service": "ats-ai-engine"})

# Resume Text Extraction / Section Identification AI Module
# API: POST /resume/extract
@app.route("/resume/extract", methods=["POST"])
def extract_sections():
    data = request.get_json()
    text = data.get("text", "")

    sections = {
        "summary": "",
        "skills": "",
        "experience": "",
        "education": "",
        "projects": "",
        "other": ""
    }

    lines = text.split('\n')
    current_section = "other"

    for line in lines:
        lower = line.lower().strip()
        if "summary" in lower or "objective" in lower:
            current_section = "summary"
        elif "skill" in lower:
            current_section = "skills"
        elif "experience" in lower or "work" in lower:
            current_section = "experience"
        elif "education" in lower:
            current_section = "education"
        elif "project" in lower:
            current_section = "projects"

        sections[current_section] += line + "\n"

    return jsonify(sections)

# Skill Extraction AI Module
# API: POST /ai/extract/skills
@app.route("/ai/extract/skills", methods=["POST"])
def extract_skills():
    data = request.get_json()
    text = data.get("text", "")

    # Very simple rule-based skill extraction
    known_skills = [
        "python", "java", "javascript", "typescript", "react",
        "node", "flask", "django", "sql", "mongodb",
        "html", "css", "git", "docker", "kubernetes",
        "aws", "azure", "gcp"
    ]

    # Normalize text and split into words
    words = text.lower().replace(",", " ").split()
    found = []

    for skill in known_skills:
        if skill in words:
            found.append(skill)

    # Remove duplicates and sort
    skills = sorted(list(set(found)))

    return jsonify({"skills": skills})

# Resume Parsing AI Module
# API: POST /resume/parse
@app.route("/resume/parse", methods=["POST"])
def parse_resume():
    data = request.get_json()
    text = data.get("text", "")

    # Very basic regex-based contact extraction
    email_match = re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)
    phone_match = re.search(r"(\+?\d[\d\s\-]{7,})", text)

    email = email_match.group(0) if email_match else ""
    phone = phone_match.group(0) if phone_match else ""

    # Heuristic name: first non-empty line that is not email/phone
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    name = ""
    if lines:
        first = lines[0]
        if email not in first and phone not in first:
            name = first

    # Reuse skills extraction logic (same known_skills list)
    known_skills = [
        "python", "java", "javascript", "typescript", "react",
        "node", "flask", "django", "sql", "mongodb",
        "html", "css", "git", "docker", "kubernetes",
        "aws", "azure", "gcp"
    ]
    words = text.lower().replace(",", " ").split()
    found_skills = sorted(list({s for s in known_skills if s in words}))

    # Rough section splitting using keywords
    sections = {
        "experience": "",
        "education": "",
        "projects": ""
    }
    current = None
    for line in text.split("\n"):
        lower = line.lower()
        if "experience" in lower or "work" in lower:
            current = "experience"
        elif "education" in lower:
            current = "education"
        elif "project" in lower:
            current = "projects"
        if current:
            sections[current] += line + "\n"

    return jsonify({
        "name": name,
        "email": email,
        "phone": phone,
        "skills": found_skills,
        "experience": sections["experience"],
        "education": sections["education"],
        "projects": sections["projects"]
    })

if __name__ == "__main__":
    app.run(debug=True)
