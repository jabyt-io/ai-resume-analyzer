from flask import Flask, render_template, request
import pdfplumber
import json
import spacy

app = Flask(__name__)
nlp = spacy.load("en_core_web_sm")

# Load skill data
with open("skills.json") as f:
    skill_data = json.load(f)

def extract_text_from_pdf(file):
    text = ""
    with pdfplumber.open(file) as pdf:
        for page in pdf.pages:
            text += page.extract_text()
    return text.lower()

def extract_skills(text):
    skills = []
    for role in skill_data:
        for skill in skill_data[role]:
            if skill in text:
                skills.append(skill)
    return list(set(skills))

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        role = request.form["role"].lower()
        resume = request.files["resume"]

        resume_text = extract_text_from_pdf(resume)
        resume_skills = extract_skills(resume_text)

        required_skills = skill_data.get(role, [])
        matched = [s for s in resume_skills if s in required_skills]
        missing = [s for s in required_skills if s not in resume_skills]

        ats_score = int((len(matched) / len(required_skills)) * 100) if required_skills else 0

        return render_template("index.html",
                               score=ats_score,
                               matched=matched,
                               missing=missing)

    return render_template("index.html")

if __name__ == "__main__":
    app.run(debug=True)
