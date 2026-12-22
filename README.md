# HireSmart AI — Resume Analyzer

A final-year student portfolio project built with Django, Python and classical NLP. Upload a resume, paste a job description and receive an explainable match score, skill gap analysis, recommendations and a PDF report. It runs locally without any paid AI key.

## 1. Quick start on Windows

Install Python 3.12 from python.org (check "Add Python to PATH"). Extract the ZIP, then open the HireSmart_AI folder.

Option A: Double-click **setup_windows.bat** once. After setup succeeds, double-click **start_windows.bat**. Open http://127.0.0.1:8000.

Option B: In VS Code, open the HireSmart_AI folder. Open a terminal (Command Prompt) and run each command:

    py -3.12 -m venv .venv
    .venv\Scripts\activate.bat
    python -m pip install -r requirements.txt
    python manage.py migrate
    python manage.py runserver

Visit http://127.0.0.1:8000. Use Get started to create your own username and password. Press Ctrl+C in the terminal to stop the server. No XAMPP, MySQL or database setup is required for local use; SQLite is created by migrate.

If PowerShell blocks activation, use Command Prompt, or run commands with .venv\Scripts\python.exe directly. If Python 3.12 is not installed, install it before setup. Installation requires internet to download packages.

## 2. macOS / Linux

    python3.12 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    python manage.py migrate
    python manage.py runserver

## 3. Test the application

1. Sign up and log in.
2. Choose Analyze.
3. Enter Python Developer Intern.
4. Upload samples/sample_resume.pdf (or samples/sample_resume.docx).
5. Copy the contents of samples/job_description.txt into Job description.
6. Click Analyze resume. Review matched and missing skills, score and suggestions.
7. Download the PDF report and check History.
8. Create another analysis and try deleting it from History.

For automated checks:

    python manage.py test
    python manage.py check

To create an optional admin user:

    python manage.py createsuperuser

Then open http://127.0.0.1:8000/admin/. There are no default passwords.

## 4. Technologies and algorithm

- Frontend: responsive HTML, custom CSS, Django templates.
- Backend: Django MVT and Django authentication, CSRF protection and ORM.
- Database: SQLite locally; PostgreSQL via DATABASE_URL for deployment.
- File extraction: pypdf and python-docx; PDF reports: ReportLab.
- NLP: curated skill vocabulary, case-insensitive regex matching, TF-IDF (unigrams and bigrams), cosine similarity.

Recognized skill coverage = number of matched recognized job skills / number of recognized job skills.
Text similarity = cosine similarity between TF-IDF vectors fitted to the resume and the job description.

Match score = 100 × (0.70 × skill coverage + 0.30 × text similarity).
If the description contains no recognized skills, the score is 100 × text similarity and coverage is unavailable. Display values are rounded; the combined score is calculated before rounding.

Role recommendations are ranked by overlap with predefined role skill sets. Improvement suggestions are rule-based, not a generative LLM. No training data or external API is used. This is an educational estimate, NOT a real employer ATS score, evaluation of proficiency or hiring prediction. Skills are treated equally, including optional and required skills. A mention of a skill doesn't establish actual competence; wording, synonyms and context can change the result. Scanned PDFs require OCR first; this project does not include OCR.

## 5. Project structure

    manage.py
    hiresmart/       settings, URLs and WSGI configuration
    analyzer/        forms, models, views, NLP engine, tests and migrations
    templates/       pages and authentication templates
    static/css/      responsive stylesheet
    samples/         fictional resume files and sample job description
    requirements.txt Python dependencies
    render.yaml      optional Render deployment blueprint

## 6. Deployment (optional)

Push the extracted project contents to your own GitHub repository. Do not commit db.sqlite3, .env or real resumes. Create a PostgreSQL database (for example, Neon) and get its connection URL. Do not share database credentials. On Render, create a Python web service linked to the repository.

- Root directory: the directory containing manage.py.
- Build command: pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate
- Start command: gunicorn hiresmart.wsgi:application
- Environment variables: DEBUG=0; SECRET_KEY (strong random value); DATABASE_URL (private PostgreSQL connection URL from your provider).
- Render's hostname is configured automatically from RENDER_EXTERNAL_HOSTNAME. For a custom domain, also set ALLOWED_HOSTS to the domain and CSRF_TRUSTED_ORIGINS to its HTTPS origin.
- Use a private database with encrypted connections. Never publish SECRET_KEY.

The included render.yaml is an optional starting configuration. Hosting pricing, supported Python versions, resource limits and account access can change; verify them before deployment. No live deployment is included or tested. A public deployment should add rate limiting, reverse-proxy request limits, monitoring and email/password reset workflows before collecting real user resumes.

## 7. Privacy and security

Original resume content and the full job description are processed to produce an analysis but are not saved in the app database. A user's derived skills, gaps, suggestions, title, score and date are retained in private history; administrators have database access. Users can delete a report. Django hashes passwords, protects forms against CSRF and checks ownership before displaying, downloading or deleting analysis records. Uploads are limited to PDF/DOCX, 5 MB and 20 PDF pages; malformed documents are rejected. Do not use this student demo to process sensitive production data without further security and privacy review.

## 8. Resume description

HireSmart AI | Python, Django, NLP, Scikit-learn, SQLite/PostgreSQL
Developed a responsive resume analysis application using skill extraction and TF-IDF cosine similarity. Implemented secure user authentication, document parsing, explainable job match scoring, skill-gap suggestions, analysis history and downloadable PDF reports.

## 9. Interview preparation

- Why TF-IDF? It weights terms based on occurrence and importance in the compared documents; cosine similarity compares their vector directions.
- Why combine skill coverage and similarity? Skill coverage is interpretable; similarity captures some additional shared wording.
- Does it predict hiring? No. The scoring weights and the role skill profiles are heuristic.
- What is MVT? Model stores data, View handles business logic and requests, Template renders HTML.
- Why use POST for delete and logout? These change application state and require CSRF protection.
- How is privacy maintained? No original document or full job description is persisted; result access is restricted to its owner.
- How could you improve it? Expand vocabulary, distinguish optional and required skills, add OCR and evaluate semantic matching against labeled examples.
