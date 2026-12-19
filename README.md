# ResumeFolio – Online Resume Builder and Portfolio System

A web application where users create an account, fill in their resume details once, choose a template, download the resume as a PDF, and publish a personal portfolio page with its own shareable link. Built as a **DevOps mini project** using HTML, CSS, JavaScript, Python Flask and GitHub, with a GitHub Actions CI/CD pipeline.

---

## 1. Introduction

Students usually make resumes in Word, keep several outdated copies, and have no simple way to show their projects online. **ResumeFolio** keeps one up-to-date resume per user, turns it into a printable PDF in two styles, and shows the same information as a public portfolio web page.

## 2. Problem Statement

Creating and maintaining a well-formatted resume is time-consuming, formatting breaks easily, and sharing projects requires building a separate website. There is no single place to keep resume data and present it both as a document and as a portfolio.

## 3. Objectives

- Let users register and securely log in.
- Provide a form-based resume builder (personal details, skills, education, experience, projects).
- Offer two resume templates and PDF download.
- Generate a public portfolio page at `/u/<username>`, with a public/private switch.
- Apply DevOps practices: Git version control, GitHub hosting, automated tests and a CI/CD pipeline with GitHub Actions, and cloud deployment.

## 4. Proposed Solution

A Flask web application that stores each user's resume in a SQLite database. The same data is rendered three ways: an editor, a printable resume and a portfolio page. Code is versioned with Git and hosted on GitHub; every push triggers a GitHub Actions pipeline that installs dependencies, runs the automated tests and starts the app to check it responds. The app can be deployed on Render directly from GitHub.

```
Developer ──git push──▶ GitHub ──▶ GitHub Actions pipeline
                                    1. Checkout code
                                    2. Set up Python
                                    3. Install dependencies
                                    4. Run pytest (19 tests)
                                    5. Start app + health check
                                         │ all green
                                         ▼
                                   Render (auto-deploy) ──▶ public URL
```

## 5. Technologies Used

| Layer | Technology |
|---|---|
| Frontend | HTML5, CSS3 (custom, responsive), JavaScript (vanilla) |
| Backend | Python 3, Flask, Jinja2 templates |
| Database | SQLite (built into Python — nothing to install) |
| Security | Werkzeug password hashing, Flask sessions, CSRF tokens, parameterized SQL |
| Testing | pytest |
| Version control | Git, GitHub |
| CI/CD | GitHub Actions |
| Deployment | Render (free web service, Gunicorn server) |

## 6. System Requirements

- Windows 10/11, macOS or Linux
- Python 3.10 or newer
- Git
- A GitHub account
- VS Code (recommended)
- Any modern browser (Chrome / Edge for PDF download)

## 7. Features

- **Accounts:** register with name, username, email and password; log in with email *or* username; logout.
- **Dashboard:** resume completeness percentage, counts of skills/projects/entries, portfolio link with copy button, tips for missing sections.
- **Design:** glassmorphism interface (frosted translucent panels over a soft gradient background, CSS `backdrop-filter`), while the resume itself stays plain white paper.
- **Resume editor:** personal details, summary with character counter, skills (live chip preview), and as many Education, Experience and Project entries as needed (add/remove with JavaScript).
- **Templates:** Classic (Cambria/Georgia serif) and Clean (Calibri/Arial), laid out like a standard Word resume, switchable in the preview.
- **Bullet points:** each line (or sentence) of an experience or project description becomes a bullet point on the resume.
- **PDF download:** "Download PDF" opens the browser's print dialog with print-only styling → *Save as PDF*.
- **Portfolio page:** `/u/<username>` with intro, contact buttons, skills, project cards, experience and education timelines. Private by default; the owner can make it public.
- **Security:** hashed passwords, login-protected pages, each user can only edit their own resume, CSRF token on every form, parameterized SQL queries, links restricted to `http(s)://` (prevents `javascript:` links).

## 8. Project Structure

```
resume-portfolio-system/
├── app.py                     # Flask application (routes, auth, resume, portfolio)
├── schema.sql                 # Database tables (created automatically)
├── requirements.txt           # Flask, gunicorn, pytest
├── .gitignore
├── README.md
├── .github/
│   └── workflows/
│       └── ci.yml             # GitHub Actions CI/CD pipeline
├── templates/
│   ├── base.html              # Layout: navbar, messages, footer
│   ├── index.html             # Home page
│   ├── register.html  login.html
│   ├── dashboard.html
│   ├── edit_resume.html       # Resume builder form
│   ├── resume.html            # Preview + Download PDF
│   ├── _resume_sheet.html     # The printable resume (both templates)
│   ├── portfolio.html         # Public portfolio page
│   └── error.html
├── static/
│   ├── css/style.css          # All styling, incl. templates and print rules
│   └── js/main.js             # Add/remove entries, validation, print, copy link
├── tests/
│   └── test_app.py            # 19 automated tests
└── docs/
    └── PRESENTATION_AND_VIVA.md
```

The database file `instance/resume.db` is created automatically the first time the app runs and is not committed to Git.

## 9. Database Design

**users**

| Column | Type | Notes |
|---|---|---|
| user_id | INTEGER, PK | auto increment |
| name | TEXT | |
| username | TEXT, UNIQUE | used in the portfolio URL |
| email | TEXT, UNIQUE | |
| password_hash | TEXT | never the plain password |
| created_at | TIMESTAMP | |

**resumes** (one per user)

| Column | Type | Notes |
|---|---|---|
| resume_id | INTEGER, PK | |
| user_id | INTEGER, UNIQUE, FK → users | one-to-one |
| full_name, job_title, email, phone, location, summary | TEXT | |
| skills | TEXT (JSON list) | e.g. `["Python","Flask"]` |
| education, experience, projects | TEXT (JSON lists) | repeating entries |
| linkedin, github, website | TEXT | only http(s) links stored |
| template | TEXT | `classic` or `modern` |
| is_public | INTEGER | 1 = portfolio visible to everyone |
| updated_at | TIMESTAMP | |

Relationship: **users 1 — 1 resumes**. Repeating sections are stored as JSON to keep the schema simple.

## 10. Installation

**Windows (Command Prompt or VS Code terminal)**
```bat
cd resume-portfolio-system
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

**macOS / Linux**
```bash
cd resume-portfolio-system
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

No database setup is needed — SQLite is part of Python.

## 11. Execution

```bash
python app.py
```

Open **http://localhost:5000** → **Get started** → register → log in → **Edit Resume** → fill in details → **Save & preview** → **Download PDF**. Tick *Make my portfolio public* and open **Portfolio** to see `http://localhost:5000/u/<your-username>`.

Stop the server with **Ctrl + C**.

## 12. Testing

```bash
python -m pytest -v
```

19 tests (each uses a fresh temporary database):

| Area | What is tested |
|---|---|
| Startup | home page loads, `/health` returns OK |
| Authentication | register, login by email and by username, wrong password, duplicate and invalid usernames, logout |
| Resume builder | save and preview, empty entries ignored, template switching, unsafe links blocked, full name required |
| Portfolio | public page visible to everyone, private page hidden from others (visible to owner), unknown user 404 |
| Access control | dashboard/editor/preview require login, users cannot see each other's resume data |

## 13. Git and GitHub Workflow

One-time setup:
```bash
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
```

Create an **empty** repository on github.com named `resume-portfolio-system` (do not add a README or .gitignore), then:
```bash
git init
git add .
git commit -m "Initial commit: Online Resume Builder and Portfolio System"
git branch -M main
git remote add origin https://github.com/<your-username>/resume-portfolio-system.git
git push -u origin main
```

If Git asks for a password, sign in through the browser window, or use a **Personal Access Token** (GitHub → Settings → Developer settings → Personal access tokens).

Everyday workflow after a change:
```bash
git status
git add .
git commit -m "Describe the change"
git push
```
Show history with `git log --oneline`. Making a few small, meaningful commits (e.g. "Add portfolio page", "Add tests") gives a good commit history for evaluation.

## 14. CI/CD Pipeline – GitHub Actions

The pipeline is defined in `.github/workflows/ci.yml` and runs automatically on every push and pull request to `main` (and manually via **Run workflow**).

| Step | What it does |
|---|---|
| 1. Checkout source code | Downloads the repository onto a fresh Ubuntu runner |
| 2. Set up Python | Installs Python 3.12 |
| 3. Install dependencies | `pip install -r requirements.txt` |
| 4. Run automated tests | `python -m pytest -v` — the pipeline fails if any test fails |
| 5. Start the app and check it responds | Starts Gunicorn and calls `/health` and the home page |

To see it: open your repository on GitHub → **Actions** tab → click the latest run → each step shows a green tick and its log. A green ✓ also appears next to the commit on the repository page.

**Continuous Deployment:** when the app is connected to Render (below) with auto-deploy on, every push that reaches `main` is deployed automatically. In the service's **Auto-Deploy** setting you can choose to deploy only after GitHub's CI checks pass, so broken code is never deployed.

## 15. Deployment on Render

1. Push the code to GitHub (section 13).
2. Sign in at https://render.com with GitHub → **New +** → **Web Service** → select the repository.
3. Settings:
   - **Runtime:** Python 3
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app`
   - **Instance Type:** Free
4. **Environment variable:** `SECRET_KEY` = any long random string.
5. Click **Create Web Service** and wait for "Live". Open `https://<your-app>.onrender.com/health` — it should show `{"status":"ok"}`.

Notes on the free plan: the service sleeps after about 15 minutes without visitors, so the first visit can take up to a minute — open it a minute before your demo. Its disk is temporary, so accounts and resumes created online are reset when the service restarts or redeploys. That is fine for a demo; for permanent data a hosted database would be needed.

## 16. Troubleshooting

| Problem | Fix |
|---|---|
| `python` is not recognized (Windows) | Reinstall Python with **Add python.exe to PATH** ticked, or use `py` instead of `python`. |
| `venv\Scripts\activate` blocked in PowerShell | Run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, or use Command Prompt. |
| `ModuleNotFoundError: No module named 'flask'` | Activate the venv first, then `pip install -r requirements.txt`. |
| Port 5000 already in use (macOS AirPlay) | Change `port=5000` to `port=5001` at the bottom of `app.py`. |
| "Your form session expired" | Reload the page and submit again. |
| Clean layout prints without the blue name colour | In the print dialog, open *More settings* and tick **Background graphics**. |
| `gunicorn` doesn't run on Windows | Normal — use `python app.py` locally; Gunicorn is only used on GitHub Actions and Render (Linux). |
| GitHub Actions run is red | Open the failed step's log; run `python -m pytest -v` locally to reproduce. |

## 17. Conclusion

ResumeFolio turns one set of resume data into an editable form, a printable PDF in two styles and a shareable portfolio page. The project demonstrates the core DevOps workflow: source code managed with Git on GitHub, automatically tested on every push by a GitHub Actions CI/CD pipeline, and deployed to the cloud on Render. Possible extensions: profile photo upload, more templates, a persistent cloud database, and custom portfolio themes.
