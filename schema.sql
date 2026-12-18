-- Online Resume Builder and Portfolio System - SQLite schema
-- The app runs this automatically on startup (tables are created only if missing).

CREATE TABLE IF NOT EXISTS users (
    user_id        INTEGER PRIMARY KEY AUTOINCREMENT,
    name           TEXT NOT NULL,
    username       TEXT NOT NULL UNIQUE,
    email          TEXT NOT NULL UNIQUE,
    password_hash  TEXT NOT NULL,
    created_at     TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS resumes (
    resume_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id        INTEGER NOT NULL UNIQUE REFERENCES users(user_id) ON DELETE CASCADE,
    full_name      TEXT NOT NULL DEFAULT '',
    job_title      TEXT NOT NULL DEFAULT '',
    email          TEXT NOT NULL DEFAULT '',
    phone          TEXT NOT NULL DEFAULT '',
    location       TEXT NOT NULL DEFAULT '',
    summary        TEXT NOT NULL DEFAULT '',
    skills         TEXT NOT NULL DEFAULT '[]',   -- JSON list of strings
    education      TEXT NOT NULL DEFAULT '[]',   -- JSON list of {degree, school, year, score}
    experience     TEXT NOT NULL DEFAULT '[]',   -- JSON list of {role, company, duration, details}
    projects       TEXT NOT NULL DEFAULT '[]',   -- JSON list of {name, tech, link, description}
    linkedin       TEXT NOT NULL DEFAULT '',
    github         TEXT NOT NULL DEFAULT '',
    website        TEXT NOT NULL DEFAULT '',
    template       TEXT NOT NULL DEFAULT 'classic',  -- 'classic' or 'modern'
    is_public      INTEGER NOT NULL DEFAULT 0,       -- 1 = portfolio page visible to everyone
    updated_at     TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
