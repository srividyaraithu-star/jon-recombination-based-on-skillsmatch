import csv
import sqlite3
from pathlib import Path

from flask import Flask, redirect, render_template, request

from model import match_jobs


app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "database.db"
JOBS_CSV = BASE_DIR / "jobs.csv"


def get_connection():
    return sqlite3.connect(DB_PATH)


def init_db():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            location TEXT,
            education TEXT,
            skills TEXT
        )
        """
    )

    cur.execute("PRAGMA table_info(users)")
    user_columns = {row[1] for row in cur.fetchall()}

    if "username" not in user_columns:
        cur.execute("ALTER TABLE users ADD COLUMN username TEXT")
        if "name" in user_columns:
            cur.execute("UPDATE users SET username = name WHERE username IS NULL")
    if "location" not in user_columns:
        cur.execute("ALTER TABLE users ADD COLUMN location TEXT")
    if "education" not in user_columns:
        cur.execute("ALTER TABLE users ADD COLUMN education TEXT")
    if "skills" not in user_columns:
        cur.execute("ALTER TABLE users ADD COLUMN skills TEXT")

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            skills TEXT NOT NULL,
            location TEXT NOT NULL
        )
        """
    )

    cur.execute("SELECT COUNT(*) FROM jobs")
    if cur.fetchone()[0] == 0 and JOBS_CSV.exists():
        with JOBS_CSV.open(newline="", encoding="utf-8") as file:
            for row in csv.DictReader(file):
                cur.execute(
                    "INSERT INTO jobs (title, skills, location) VALUES (?, ?, ?)",
                    (
                        row.get("title", "").strip(),
                        row.get("skills", "").strip(),
                        row.get("location", "").strip(),
                    ),
                )

    conn.commit()
    conn.close()


def fetch_all_jobs():
    conn = get_connection()
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute("SELECT title, skills, location FROM jobs ORDER BY id DESC")
    jobs = [dict(row) for row in cur.fetchall()]
    conn.close()
    return jobs


init_db()


@app.route("/")
@app.route("/en")
@app.route("/hi")
@app.route("/te")
def index():
    return render_template("index.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "SELECT id FROM users WHERE username = ? AND password = ?",
            (username, password),
        )
        user = cur.fetchone()
        conn.close()

        if user:
            return redirect("/welcome")

        error = "Invalid username or password"

    return render_template("login.html", error=error)


@app.route("/register", methods=["GET", "POST"])
def register():
    error = None

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        location = request.form.get("location", "").strip()
        education = request.form.get("education", "").strip()
        skills = request.form.get("skills", "").strip()

        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute(
                """
                INSERT INTO users (username, password, location, education, skills)
                VALUES (?, ?, ?, ?, ?)
                """,
                (username, password, location, education, skills),
            )
            conn.commit()
            conn.close()
            return redirect("/login")
        except sqlite3.IntegrityError:
            error = "Username already exists"

    return render_template("register.html", error=error)


@app.route("/welcome")
def welcome():
    return render_template("welcome.html")


@app.route("/result", methods=["GET", "POST"])
def result():
    jobs = []
    skills = ""
    location = ""

    if request.method == "POST":
        skills = request.form.get("skills", "").strip()
        location = request.form.get("location", "").strip()
        if skills or location:
            jobs = match_jobs(skills, location)

    return render_template(
        "result.html",
        jobs=jobs,
        skills=skills,
        location=location,
        searched=request.method == "POST",
    )


@app.route("/add_job", methods=["GET", "POST"])
def add_job():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        skills = request.form.get("skills", "").strip()
        location = request.form.get("location", "").strip()

        if title and skills and location:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO jobs (title, skills, location) VALUES (?, ?, ?)",
                (title, skills, location),
            )
            conn.commit()
            conn.close()
            return redirect("/all_jobs")

    return render_template("add_job.html")


@app.route("/all_jobs")
def all_jobs():
    return render_template("all_job_list.html", jobs=fetch_all_jobs())


if __name__ == "__main__":
    app.run(debug=True)
