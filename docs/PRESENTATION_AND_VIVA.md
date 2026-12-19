# ResumeFolio – Presentation Content & Viva Questions

## Presentation (10 slides, about 8 minutes)

**Slide 1 – Title**
Online Resume Builder and Portfolio System (ResumeFolio) · DevOps Mini Project · Name, USN, Guide, College.

**Slide 2 – Problem Statement**
- Resumes made in Word are hard to format and keep up to date.
- Students have many outdated copies.
- Showing projects online needs a separate website.

**Slide 3 – Objectives**
- Build a resume through a simple form.
- Two templates and PDF download.
- Shareable portfolio page from the same data.
- Apply DevOps: Git, GitHub, automated testing, CI/CD with GitHub Actions, deployment.

**Slide 4 – Proposed Solution & Architecture**
Browser → Flask → SQLite. One resume per user, shown three ways: editor, printable resume, portfolio page. Pipeline: Developer → git push → GitHub → GitHub Actions (checkout, install, test, health check) → Render.

**Slide 5 – Technology Stack**
HTML, CSS, JavaScript · Python Flask · SQLite · Git & GitHub · GitHub Actions · pytest · Render.

**Slide 6 – Modules**
1. Authentication (register, login, logout)
2. Dashboard (completeness, stats, portfolio link)
3. Resume builder (details, skills, education, experience, projects)
4. Preview & PDF (Classic / Clean templates)
5. Portfolio page (public / private)

**Slide 7 – Database Design**
`users` (user_id, name, username, email, password_hash) 1 — 1 `resumes` (personal fields, skills/education/experience/projects as JSON, template, is_public).

**Slide 8 – DevOps Implementation**
Git commit history · GitHub repository · `.github/workflows/ci.yml` with 5 steps · 19 automated tests · auto-deploy to Render.

**Slide 9 – Screenshots / Live Demo**
Home, register, editor, Classic and Clean resume, downloaded PDF, portfolio page, GitHub Actions green run, commit history.

**Slide 10 – Conclusion & Future Scope**
A working, tested and continuously integrated application. Future: photo upload, more templates, persistent cloud database, custom themes.

### Suggested demo order (5 minutes)
1. Show the GitHub repository and `git log --oneline` / commit history.
2. Open the **Actions** tab → latest run → all steps green, open the test step log (19 passed).
3. Run the app (`python app.py` or the Render URL).
4. Register → log in → fill the resume → Save & preview.
5. Switch Classic ↔ Clean → Download PDF.
6. Make portfolio public → open `/u/<username>` in a private/incognito window.
7. Live CI demo (optional): change a small text, `git commit` + `git push`, show the new pipeline run starting.

---

## Viva Questions & Answers

**1. What is DevOps?**
A set of practices that brings development and operations together so software is built, tested and released quickly and reliably, using automation and continuous feedback.

**2. Which DevOps practices does your project show?**
Version control with Git, collaboration and hosting on GitHub, automated testing with pytest, continuous integration with GitHub Actions, and continuous deployment to Render.

**3. What is the difference between Git and GitHub?**
Git is a version control tool that runs on your computer and tracks changes. GitHub is an online service that hosts Git repositories and adds collaboration features like Actions, issues and pull requests.

**4. Explain `git add`, `git commit`, `git push`.**
`add` stages changes, `commit` saves a snapshot of staged changes in the local repository with a message, `push` uploads local commits to the remote repository on GitHub.

**5. What is a branch? Which branch do you use?**
A branch is an independent line of development. We use `main`; the pipeline runs on every push to `main`.

**6. What is `.gitignore`? What did you ignore?**
A file listing what Git should not track. We ignore the virtual environment, Python cache files and the local database file, so only source code goes to GitHub.

**7. What is CI/CD?**
Continuous Integration: every change is automatically built and tested. Continuous Delivery/Deployment: tested changes are automatically released. In our project GitHub Actions does CI and Render auto-deploys.

**8. What is GitHub Actions?**
GitHub's built-in automation service. A workflow written in YAML runs on GitHub's servers when an event such as a push happens.

**9. Explain your workflow file.**
`ci.yml` runs on push and pull request to `main`. On an Ubuntu runner it checks out the code, sets up Python 3.12, installs requirements, runs pytest, then starts the app with Gunicorn and checks `/health` and the home page respond.

**10. What happens if a test fails?**
That step fails, the run is marked red with a ✗ on the commit, later steps don't run, and (with "wait for CI checks") Render won't deploy the broken code.

**11. What are workflow, job, step and runner?**
A workflow is the whole automated process (the YAML file); a job is a group of steps that runs on one machine; a step is a single command or action; a runner is the machine (here GitHub-hosted Ubuntu) that executes the job.

**12. GitHub Actions vs Jenkins?**
Jenkins is a self-hosted server you install and configure with plugins and a Jenkinsfile. GitHub Actions is hosted by GitHub, configured with a YAML file in the repository, and needs no installation.

**13. Why Flask?**
It is a lightweight Python framework with simple routing, Jinja2 templates and sessions — enough for this project without extra complexity.

**14. Why SQLite instead of MySQL?**
SQLite is built into Python, needs no server or setup and stores data in one file, which keeps the project simple. For many users or permanent cloud storage we would move to MySQL/PostgreSQL.

**15. How is the resume converted to PDF?**
The preview page has print-only CSS (`@media print`) that hides everything except the resume and sets A4 size. "Download PDF" calls `window.print()` and the user chooses "Save as PDF". No extra library is needed.

**16. How do the two templates work?**
Both use the same HTML; the sheet gets a class `tpl-classic` or `tpl-modern` (shown as "Clean"), and CSS changes the font, header alignment and heading style. They use standard resume fonts (Cambria, Calibri) so the PDF looks like a normal Word resume.

**16a. What is glassmorphism and how did you implement it?**
A UI style with frosted, semi-transparent panels over a colourful background. It is done in CSS with a translucent `rgba` background, a light border and `backdrop-filter: blur()` on each panel, over soft blurred colour shapes behind the page.

**17. How are passwords stored?**
As salted hashes using Werkzeug's `generate_password_hash`; login uses `check_password_hash`. The original password is never stored.

**18. How do you prevent SQL injection?**
All queries use `?` placeholders with values passed separately, so user input is never joined into the SQL text.

**19. How do you make sure users edit only their own resume?**
The resume is always loaded and updated using `user_id` from the server-side session, never an ID from the URL or form.

**20. What is CSRF and how did you handle it?**
Cross-Site Request Forgery tricks a logged-in browser into submitting a form. Each session gets a random token included in every form; POST requests without the right token are rejected.

**21. How is the portfolio kept private?**
`is_public` is 0 by default. `/u/<username>` returns 404 to others unless it's 1; the owner can always see their own page.

**22. Why are only http/https links allowed?**
A link like `javascript:...` could run code when clicked (XSS). The app adds `https://` to links that don't start with http(s).

**23. What does JavaScript do in your project?**
Adds and removes Education/Experience/Project entries, shows skills as chips while typing, validates forms, counts characters, opens the print dialog and copies the portfolio link.

**24. What is Gunicorn and why is it used?**
A production WSGI server for Python web apps. Flask's built-in server is for development; Gunicorn is used on GitHub Actions and Render.

**25. Limitations and future scope?**
No photo upload; on Render's free plan data resets on restart and the app sleeps when idle. Future: photo upload, more templates, a persistent cloud database, custom portfolio themes.
