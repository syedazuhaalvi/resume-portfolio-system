"""Automated tests for the Online Resume Builder and Portfolio System.

Each test gets a fresh, temporary SQLite database.
Run with:  python -m pytest -v
"""
import os
import sys

import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app  # noqa: E402


@pytest.fixture
def client(tmp_path):
    app = create_app({
        "TESTING": True,
        "DATABASE": str(tmp_path / "test.db"),
        "CSRF_ENABLED": False,
        "SECRET_KEY": "test",
    })
    return app.test_client()


def register(client, name="Ananya Sharma", username="ananya", email="ananya@test.com", password="secret123"):
    return client.post("/register", data={
        "name": name, "username": username, "email": email,
        "password": password, "confirm_password": password,
    }, follow_redirects=True)


def login(client, login_id="ananya@test.com", password="secret123"):
    return client.post("/login", data={"login": login_id, "password": password}, follow_redirects=True)


RESUME = {
    "full_name": "Ananya Sharma",
    "job_title": "Computer Science Student",
    "email": "ananya@test.com",
    "phone": "+91 98765 43210",
    "location": "Bengaluru",
    "summary": "Final year student who enjoys building web apps.",
    "skills": "Python, Flask, Git",
    "edu_degree[]": ["B.E. Computer Science", ""],
    "edu_school[]": ["ABC Institute", ""],
    "edu_year[]": ["2023 - 2027", ""],
    "edu_score[]": ["8.7 CGPA", ""],
    "proj_name[]": ["Library App"],
    "proj_tech[]": ["Flask, SQLite"],
    "proj_link[]": ["github.com/ananya/library"],
    "proj_description[]": ["Manage books and members."],
    "github": "github.com/ananya",
    "template": "modern",
    "is_public": "1",
}


def save_resume(client, **changes):
    data = dict(RESUME, **changes)
    return client.post("/resume/edit", data=data, follow_redirects=True)


# ---------- Startup ----------
def test_home_page_loads(client):
    res = client.get("/")
    assert res.status_code == 200
    assert b"ResumeFolio" in res.data


def test_health_check(client):
    assert client.get("/health").get_json() == {"status": "ok"}


# ---------- Authentication ----------
def test_register_and_login_with_email(client):
    assert b"Account created" in register(client).data
    res = login(client)
    assert b"Welcome back" in res.data


def test_login_with_username(client):
    register(client)
    assert b"Welcome back" in login(client, login_id="ananya").data


def test_wrong_password_rejected(client):
    register(client)
    assert b"Invalid email/username or password" in login(client, password="nope123").data


def test_duplicate_username_rejected(client):
    register(client)
    res = register(client, email="other@test.com")
    assert b"already taken" in res.data


def test_invalid_username_rejected(client):
    res = register(client, username="Bad Name!")
    assert b"Username must be" in res.data


def test_logout(client):
    register(client)
    login(client)
    client.get("/logout")
    res = client.get("/dashboard")
    assert res.status_code == 302 and "/login" in res.headers["Location"]


# ---------- Resume builder ----------
def test_save_resume_and_preview(client):
    register(client)
    login(client)
    res = save_resume(client)
    assert b"Resume saved" in res.data
    res = client.get("/resume/preview")
    assert res.status_code == 200
    for text in (b"Computer Science Student", b"Library App", b"B.E. Computer Science", b"Flask"):
        assert text in res.data
    assert b"tpl-modern" in res.data


def test_empty_rows_are_ignored(client):
    register(client)
    login(client)
    save_resume(client)
    res = client.get("/dashboard")
    # one education row saved, the empty second row skipped
    assert b"filled in" in res.data


def test_switch_template_in_preview(client):
    register(client)
    login(client)
    save_resume(client)
    assert b"tpl-classic" in client.get("/resume/preview?template=classic").data


def test_links_are_made_safe(client):
    register(client)
    login(client)
    save_resume(client, github="javascript:alert(1)")
    res = client.get("/resume/preview")
    assert b'href="javascript:' not in res.data
    assert b"https://github.com/ananya/library" in res.data


def test_full_name_required(client):
    register(client)
    login(client)
    assert b"Full name is required" in save_resume(client, full_name="").data


# ---------- Portfolio ----------
def test_public_portfolio_visible_to_everyone(client):
    register(client)
    login(client)
    save_resume(client)
    client.get("/logout")
    res = client.get("/u/ananya")
    assert res.status_code == 200
    assert b"Library App" in res.data


def test_private_portfolio_hidden(client):
    register(client)
    login(client)
    data = dict(RESUME)
    data.pop("is_public")
    client.post("/resume/edit", data=data)
    # owner can still see it
    assert client.get("/u/ananya").status_code == 200
    client.get("/logout")
    assert client.get("/u/ananya").status_code == 404


def test_unknown_portfolio_404(client):
    assert client.get("/u/nobody").status_code == 404


# ---------- Access restrictions ----------
def test_pages_require_login(client):
    for url in ("/dashboard", "/resume/edit", "/resume/preview"):
        res = client.get(url)
        assert res.status_code == 302 and "/login" in res.headers["Location"]


def test_users_only_edit_their_own_resume(client):
    register(client)
    register(client, name="Rahul K", username="rahul", email="rahul@test.com")
    login(client, login_id="rahul")
    save_resume(client, full_name="Rahul K", job_title="Rahul's headline")
    client.get("/logout")
    login(client)
    res = client.get("/resume/preview")
    assert b"Rahul" not in res.data


def test_descriptions_become_bullet_points(client):
    register(client)
    login(client)
    save_resume(client, **{"exp_role[]": ["Web Development Intern"], "exp_company[]": ["ZZZ Technology"],
                           "exp_duration[]": ["Jun 2026 - Sep 2026"],
                           "exp_details[]": ["Built the dashboard\nFixed mobile layout bugs"]})
    res = client.get("/resume/preview")
    assert b"<li>Built the dashboard</li>" in res.data
    assert b"<li>Fixed mobile layout bugs</li>" in res.data
