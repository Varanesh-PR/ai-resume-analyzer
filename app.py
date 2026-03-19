import os
from flask import Flask, render_template, request
import PyPDF2
import spacy

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'

# Load NLP model
nlp = spacy.load("en_core_web_sm")

# Skill list (you can expand)
SKILLS = [
    "python", "java", "c++", "sql", "html", "css",
    "javascript", "react", "node", "flask", "django"
]

# -------------------------------
# Extract text from PDF
# -------------------------------
def extract_text(file_path):
    text = ""
    with open(file_path, "rb") as file:
        reader = PyPDF2.PdfReader(file)
        for page in reader.pages:
            if page.extract_text():
                text += page.extract_text()
    return text.lower()


# -------------------------------
# NLP Skill Detection
# -------------------------------
def analyze_resume(text):
    doc = nlp(text)

    found_skills = set()

    for token in doc:
        if token.text.lower() in SKILLS:
            found_skills.add(token.text.lower())

    score = min(len(found_skills) * 10, 100)
    missing_skills = list(set(SKILLS) - found_skills)

    return list(found_skills), missing_skills, score


# -------------------------------
# Job Description Matching
# -------------------------------
def match_job_description(resume_text, job_desc):
    resume_words = set(resume_text.split())
    job_words = set(job_desc.lower().split())

    if len(job_words) == 0:
        return 0

    matched = resume_words.intersection(job_words)
    score = int(len(matched) / len(job_words) * 100)

    return score


# -------------------------------
# Suggestions
# -------------------------------
def get_suggestions(missing_skills):
    suggestions = []

    for skill in missing_skills:
        suggestions.append(f"Try adding {skill} projects or experience")

    return suggestions


# -------------------------------
# Main Route
# -------------------------------
@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":

        file = request.files["resume"]
        job_desc = request.form.get("job_desc", "")

        if file:
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
            file.save(filepath)

            text = extract_text(filepath)

            found, missing, score = analyze_resume(text)
            match_score = match_job_description(text, job_desc)
            suggestions = get_suggestions(missing)

            return render_template(
                "index.html",
                found=found,
                missing=missing,
                score=score,
                match_score=match_score,
                suggestions=suggestions
            )

    return render_template("index.html")


if __name__ == "__main__":
    if not os.path.exists("uploads"):
        os.makedirs("uploads")
    app.run(debug=True)