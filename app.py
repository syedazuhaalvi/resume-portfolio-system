"""Online Resume Builder and Portfolio System - Flask application."""
import json
import os
import re
import secrets
import sqlite3
from functools import wraps

from flask import (Flask, abort, flash, g, redirect, render_template, request,
                   session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
USERNAME_RE = re.compile(r"^[a-z0-9_-]{3,30}$")
TEMPLATES = {"classic": "Classic", "modern": "Clean"}


# --------------------------------------------------------------------------
# App factory
# --------------------------------------------------------------------------
def create_app(test_config=None):
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=os.environ.get("SECRET_KEY", "dev-only-change-me"),
        DATABASE=os.environ.get("DATABASE_PATH", os.path.join(BASE_DIR, "instance", "resume.db")),
        CSRF_ENABLED=True,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
    )
    if test_config:
        app.config.update(test_config)

    @app.template_filter("points")
    def points(text):
        """Turn a description into bullet points: one per line, or one per sentence."""
        lines = [l.strip(" -•\t") for l in (text or "").splitlines() if l.strip(" -•\t")]
        if len(lines) == 1:
            lines = [s.strip() for s in re.split(r"(?<=[.!?])\s+(?=[A-Z])", lines[0]) if s.strip()]
        return lines

    @app.template_filter("shorturl")
    def shorturl(url):
        url = re.sub(r"^https?://(www\.)?", "", url or "")
        return url.rstrip("/")

    os.makedirs(os.path.dirname(app.config["DATABASE"]) or ".", exist_ok=True)
    init_db(app)
    app.teardown_appcontext(close_db)
    register_security(app)
    register_routes(app)
    return app


# --------------------------------------------------------------------------
# Database (SQLite - built into Python, no installation needed)
# --------------------------------------------------------------------------
def init_db(app):
    with open(os.path.join(BASE_DIR, "schema.sql"), encoding="utf-8") as f:
        schema = f.read()
    conn = sqlite3.connect(app.config["DATABASE"])
    conn.executescript(schema)
    conn.close()


def get_db():
    if "db" not in g:
        from flask import current_app
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(exc=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def query(sql, params=(), one=False):
    rows = [dict(r) for r in get_db().execute(sql, params).fetchall()]
    return (rows[0] if rows else None) if one else rows


def execute(sql, params=()):
    db = get_db()
    cur = db.execute(sql, params)
    db.commit()
    return cur.lastrowid


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------
def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to continue.", "warning")
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped


def register_security(app):
    @app.before_request
    def csrf_protect():
        if not app.config.get("CSRF_ENABLED") or request.method != "POST":
            return
        token = session.get("csrf_token")
        if not token or token != request.form.get("csrf_token"):
            abort(400, description="Your form session expired. Please reload the page and try again.")

    @app.context_processor
    def inject_globals():
        if "csrf_token" not in session:
            session["csrf_token"] = secrets.token_hex(16)
        return {
            "csrf_token": session["csrf_token"],
            "logged_in": "user_id" in session,
            "current_name": session.get("name"),
        }


def safe_url(value):
    """Only allow http(s) links so nobody can store a javascript: link."""
    value = (value or "").strip()
    if not value:
        return ""
    if not value.lower().startswith(("http://", "https://")):
        value = "https://" + value
    return value[:300]


def load_resume(row):
    """Turn a database row into a dict with JSON fields decoded."""
    if not row:
        return None
    resume = dict(row)
    for key in ("skills", "education", "experience", "projects"):
        try:
            resume[key] = json.loads(resume[key] or "[]")
        except ValueError:
            resume[key] = []
    return resume


def collect_rows(form, prefix, fields, required):
    """Read repeated form inputs (e.g. edu_degree[]) into a list of dicts."""
    columns = {f: form.getlist(f"{prefix}_{f}[]") for f in fields}
    count = max((len(v) for v in columns.values()), default=0)
    rows = []
    for i in range(count):
        item = {f: (columns[f][i].strip() if i < len(columns[f]) else "") for f in fields}
        if item[required]:  # skip empty rows
            rows.append(item)
    return rows[:20]


def completeness(resume):
    checks = [
        resume["full_name"], resume["job_title"], resume["email"], resume["phone"],
        resume["summary"], resume["skills"], resume["education"], resume["projects"],
    ]
    return round(100 * sum(1 for c in checks if c) / len(checks))


def current_resume():
    return load_resume(query("SELECT * FROM resumes WHERE user_id = ?", (session["user_id"],), one=True))


# --------------------------------------------------------------------------
# Routes
# --------------------------------------------------------------------------
def register_routes(app):

    @app.route("/health")
    def health():
        return {"status": "ok"}, 200

    @app.route("/")
    def index():
        return render_template("index.html")

    # ---------------- Authentication ----------------
    @app.route("/register", methods=["GET", "POST"])
    def register():
        if "user_id" in session:
            return redirect(url_for("dashboard"))
        form = {}
        if request.method == "POST":
            form = request.form
            name = form.get("name", "").strip()
            username = form.get("username", "").strip().lower()
            email = form.get("email", "").strip().lower()
            password = form.get("password", "")
            errors = []
            if len(name) < 2:
                errors.append("Please enter your full name.")
            if not USERNAME_RE.match(username):
                errors.append("Username must be 3-30 characters: letters, numbers, - or _.")
            if "@" not in email or "." not in email.split("@")[-1]:
                errors.append("Please enter a valid email address.")
            if len(password) < 6:
                errors.append("Password must be at least 6 characters.")
            if password != form.get("confirm_password", ""):
                errors.append("Passwords do not match.")
            if not errors and query("SELECT 1 FROM users WHERE username = ?", (username,), one=True):
                errors.append("That username is already taken.")
            if not errors and query("SELECT 1 FROM users WHERE email = ?", (email,), one=True):
                errors.append("An account with this email already exists.")
            if errors:
                for e in errors:
                    flash(e, "danger")
            else:
                user_id = execute(
                    "INSERT INTO users (name, username, email, password_hash) VALUES (?, ?, ?, ?)",
                    (name, username, email, generate_password_hash(password)),
                )
                # Every user gets one resume, pre-filled with their name and email.
                execute("INSERT INTO resumes (user_id, full_name, email) VALUES (?, ?, ?)", (user_id, name, email))
                flash("Account created. Log in to start your resume.", "success")
                return redirect(url_for("login"))
        return render_template("register.html", form=form)

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if "user_id" in session:
            return redirect(url_for("dashboard"))
        if request.method == "POST":
            login_id = request.form.get("login", "").strip().lower()
            password = request.form.get("password", "")
            user = query("SELECT * FROM users WHERE email = ? OR username = ?", (login_id, login_id), one=True)
            if user and check_password_hash(user["password_hash"], password):
                session.clear()
                session["user_id"] = user["user_id"]
                session["name"] = user["name"]
                session["username"] = user["username"]
                flash("Welcome back.", "success")
                return redirect(url_for("dashboard"))
            flash("Invalid email/username or password.", "danger")
        return render_template("login.html")

    @app.route("/logout")
    def logout():
        session.clear()
        flash("You have been logged out.", "info")
        return redirect(url_for("login"))

    # ---------------- Dashboard & resume ----------------
    @app.route("/dashboard")
    @login_required
    def dashboard():
        resume = current_resume()
        return render_template("dashboard.html", r=resume, score=completeness(resume),
                               username=session["username"])

    @app.route("/resume/edit", methods=["GET", "POST"])
    @login_required
    def edit_resume():
        resume = current_resume()
        if request.method == "POST":
            f = request.form
            full_name = f.get("full_name", "").strip()[:100]
            email = f.get("email", "").strip()[:150]
            if len(full_name) < 2:
                flash("Full name is required.", "danger")
                return redirect(url_for("edit_resume"))
            skills = [s.strip() for s in f.get("skills", "").split(",") if s.strip()][:40]
            education = collect_rows(f, "edu", ["degree", "school", "year", "score"], "degree")
            experience = collect_rows(f, "exp", ["role", "company", "duration", "details"], "role")
            projects = collect_rows(f, "proj", ["name", "tech", "link", "description"], "name")
            for p in projects:
                p["link"] = safe_url(p["link"])
            template = f.get("template") if f.get("template") in TEMPLATES else "classic"
            execute(
                """UPDATE resumes SET full_name = ?, job_title = ?, email = ?, phone = ?, location = ?,
                   summary = ?, skills = ?, education = ?, experience = ?, projects = ?,
                   linkedin = ?, github = ?, website = ?, template = ?, is_public = ?,
                   updated_at = CURRENT_TIMESTAMP
                   WHERE user_id = ?""",
                (
                    full_name, f.get("job_title", "").strip()[:100], email,
                    f.get("phone", "").strip()[:30], f.get("location", "").strip()[:100],
                    f.get("summary", "").strip()[:1500],
                    json.dumps(skills), json.dumps(education), json.dumps(experience), json.dumps(projects),
                    safe_url(f.get("linkedin")), safe_url(f.get("github")), safe_url(f.get("website")),
                    template, 1 if f.get("is_public") else 0,
                    session["user_id"],
                ),
            )
            flash("Resume saved.", "success")
            return redirect(url_for("preview_resume") if f.get("action") == "preview" else url_for("edit_resume"))
        return render_template("edit_resume.html", r=resume, templates=TEMPLATES)

    @app.route("/resume/preview")
    @login_required
    def preview_resume():
        resume = current_resume()
        chosen = request.args.get("template")
        if chosen in TEMPLATES:
            resume["template"] = chosen
        return render_template("resume.html", r=resume, templates=TEMPLATES)

    # ---------------- Public portfolio ----------------
    @app.route("/u/<username>")
    def portfolio(username):
        row = query(
            "SELECT r.*, u.username FROM resumes r JOIN users u ON r.user_id = u.user_id WHERE u.username = ?",
            (username.lower(),), one=True,
        )
        resume = load_resume(row)
        owner_viewing = resume and session.get("user_id") == resume["user_id"]
        if not resume or not (resume["is_public"] or owner_viewing):
            abort(404)
        return render_template("portfolio.html", r=resume, owner_viewing=owner_viewing)

    # ---------------- Errors ----------------
    @app.errorhandler(404)
    def not_found(e):
        return render_template("error.html", code=404, message="This page does not exist or is private."), 404

    @app.errorhandler(400)
    def bad_request(e):
        return render_template("error.html", code=400, message=e.description), 400


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
