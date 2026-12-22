"""Local NLP pipeline: no external AI service and no trained hiring model."""
import io
import re
import zipfile
from docx import Document
from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

MAX_BYTES = 5 * 1024 * 1024
MAX_TEXT = 100_000
SKILLS = {
    "Python": ["python"], "Java": ["java"], "JavaScript": ["javascript", "js"],
    "TypeScript": ["typescript"], "C++": ["c++"], "C#": ["c#"],
    "HTML": ["html", "html5"], "CSS": ["css", "css3"],
    "React": ["react", "reactjs", "react.js"], "Angular": ["angular"],
    "Vue": ["vue", "vue.js", "vuejs"], "Django": ["django"],
    "Flask": ["flask"], "FastAPI": ["fastapi"], "Node.js": ["node.js", "nodejs"],
    "Express": ["express.js", "expressjs", "express"], "PHP": ["php"],
    "Laravel": ["laravel"], "Spring Boot": ["spring boot"],
    "SQL": ["sql", "structured query language"], "MySQL": ["mysql"],
    "PostgreSQL": ["postgresql", "postgres"], "MongoDB": ["mongodb"],
    "SQLite": ["sqlite"], "Redis": ["redis"], "Git": ["git", "github", "gitlab"],
    "REST API": ["rest api", "restful api", "rest apis", "restful services"],
    "Docker": ["docker"], "Kubernetes": ["kubernetes", "k8s"], "AWS": ["aws", "amazon web services"],
    "Azure": ["azure"], "GCP": ["gcp", "google cloud"],
    "Linux": ["linux"], "CI/CD": ["ci/cd", "continuous integration", "continuous delivery"],
    "Jenkins": ["jenkins"], "Terraform": ["terraform"], "Ansible": ["ansible"],
    "Machine Learning": ["machine learning", "ml"], "Deep Learning": ["deep learning"],
    "NLP": ["nlp", "natural language processing"], "Computer Vision": ["computer vision"],
    "Scikit-learn": ["scikit-learn", "scikit learn", "sklearn"],
    "Pandas": ["pandas"], "NumPy": ["numpy"], "TensorFlow": ["tensorflow"],
    "PyTorch": ["pytorch"], "Matplotlib": ["matplotlib"], "Seaborn": ["seaborn"],
    "Data Analysis": ["data analysis", "data analytics"], "Statistics": ["statistics"],
    "Excel": ["excel", "microsoft excel"], "Power BI": ["power bi"], "Tableau": ["tableau"],
    "Spark": ["apache spark", "pyspark"], "Hadoop": ["hadoop"],
    "Selenium": ["selenium"], "Pytest": ["pytest"], "Unit Testing": ["unit testing", "unit tests"],
    "Agile": ["agile", "scrum"], "Figma": ["figma"], "UX Design": ["ux design", "user experience design"],
    "Communication": ["communication", "communication skills"], "Problem Solving": ["problem solving", "problem-solving"],
    "Teamwork": ["teamwork", "team collaboration"], "Cybersecurity": ["cybersecurity", "cyber security"],
}
ROLE_SKILLS = {
    "Python Developer": {"Python", "Django", "Flask", "SQL", "REST API", "Git", "FastAPI"},
    "Frontend Developer": {"HTML", "CSS", "JavaScript", "React", "TypeScript", "Git", "Angular", "Vue"},
    "Full Stack Developer": {"HTML", "CSS", "JavaScript", "React", "Django", "Node.js", "SQL", "REST API", "Git"},
    "ML Engineer (Entry Level)": {"Python", "Machine Learning", "Deep Learning", "Scikit-learn", "Pandas", "NumPy", "TensorFlow", "PyTorch", "NLP"},
    "Data Analyst": {"Python", "SQL", "Excel", "Pandas", "Statistics", "Power BI", "Tableau", "Data Analysis"},
    "DevOps Engineer (Entry Level)": {"Linux", "Docker", "Kubernetes", "CI/CD", "AWS", "Git", "Jenkins", "Terraform"},
    "QA Engineer": {"Selenium", "Pytest", "Unit Testing", "Python", "Java", "SQL", "Agile"},
    "Java Developer": {"Java", "Spring Boot", "SQL", "REST API", "Git", "Unit Testing"},
}

def extract_resume(upload):
    if upload.size > MAX_BYTES:
        raise ValueError("Upload a resume smaller than 5 MB.")
    name = upload.name.lower()
    data = upload.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("Upload a resume smaller than 5 MB.")
    try:
        if name.endswith(".pdf"):
            if not data.startswith(b"%PDF"):
                raise ValueError("This file is not a valid PDF.")
            reader = PdfReader(io.BytesIO(data))
            if reader.is_encrypted:
                raise ValueError("Remove the PDF password before uploading.")
            if len(reader.pages) > 20:
                raise ValueError("Upload a resume with no more than 20 pages.")
            parts = []
            for page in reader.pages:
                parts.append(page.extract_text() or "")
                if sum(map(len, parts)) > MAX_TEXT:
                    raise ValueError("The resume contains too much text.")
            text = "\n".join(parts)
        elif name.endswith(".docx"):
            with zipfile.ZipFile(io.BytesIO(data)) as archive:
                entries = archive.infolist()
                if len(entries) > 1000 or sum(e.file_size for e in entries) > 30 * 1024 * 1024:
                    raise ValueError("The Word document is too complex.")
                if "word/document.xml" not in archive.namelist():
                    raise ValueError("This is not a valid Word document.")
            doc = Document(io.BytesIO(data))
            paragraphs = [p.text for p in doc.paragraphs]
            paragraphs.extend(cell.text for table in doc.tables for row in table.rows for cell in row.cells)
            text = "\n".join(paragraphs)
        else:
            raise ValueError("Choose a PDF or DOCX file.")
    except ValueError:
        raise
    except Exception as exc:
        raise ValueError("Could not read this file. Try exporting it as a text-based PDF or DOCX.") from exc
    if not text.strip() or len(text.strip()) < 40:
        raise ValueError("Not enough readable text. Scanned or image-only resumes need OCR first.")
    if len(text) > MAX_TEXT:
        raise ValueError("The resume contains too much text.")
    return text

def identify_skills(text):
    text = text.lower()
    found = []
    for skill, aliases in SKILLS.items():
        for alias in aliases:
            pattern = r"(?<![\w+#])" + re.escape(alias) + r"(?![\w+#])"
            if re.search(pattern, text):
                found.append(skill)
                break
    return sorted(found, key=str.casefold)

def compare(resume, description):
    """70% recognized skill coverage + 30% TF-IDF cosine similarity.
    When no job skills are recognized, use similarity alone."""
    resume_skills = identify_skills(resume)
    job_skills = identify_skills(description)
    a, b = set(resume_skills), set(job_skills)
    matched = sorted(a & b, key=str.casefold)
    missing = sorted(b - a, key=str.casefold)
    try:
        vectors = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), max_features=10000).fit_transform([resume, description])
        similarity = max(0.0, min(1.0, float(cosine_similarity(vectors[0], vectors[1])[0, 0])))
    except ValueError:
        similarity = 0.0
    coverage = len(matched) / len(job_skills) if job_skills else None
    score = 0.7 * coverage + 0.3 * similarity if coverage is not None else similarity
    roles = []
    for role, skills in ROLE_SKILLS.items():
        overlap = a & skills
        if overlap:
            roles.append({"name": role, "score": round(100 * len(overlap) / len(skills))})
    roles.sort(key=lambda r: (-r["score"], r["name"]))
    suggestions = []
    if missing:
        suggestions.append("Review these job skills: " + ", ".join(missing[:8]) + ". Build experience in them; list only skills you actually have.")
    if not job_skills:
        suggestions.append("No known job skills were detected. Add a more specific job description or review its requirements manually.")
    if similarity < 0.35:
        suggestions.append("Tailor your project descriptions to the responsibilities in the job posting using accurate, relevant language.")
    if not re.search(r"\b(projects?|internship|experience)\b", resume, re.I):
        suggestions.append("Include a projects, internship or experience section with your actual contributions.")
    if not re.search(r"\d+\s*%|\b\d+\+?\s+(?:users|records|projects|features|clients)", resume, re.I):
        suggestions.append("Add measurable achievements where you can verify the numbers.")
    suggestions.append("Keep headings clear, proofread the resume, and avoid keyword stuffing.")
    return {"score": round(100 * score), "similarity": round(100 * similarity),
            "coverage": round(100 * coverage) if coverage is not None else None,
            "resume_skills": resume_skills, "matched": matched, "missing": missing,
            "roles": roles[:3], "suggestions": suggestions}
