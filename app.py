
import os
from functools import wraps

import psycopg2
from psycopg2.extras import RealDictCursor
from psycopg2 import IntegrityError

from dotenv import load_dotenv
from flask import (
    Flask, render_template, request, redirect,
    url_for, session, flash
)
from werkzeug.security import generate_password_hash, check_password_hash

# Load latest environment variables from .env
load_dotenv(override=True)

app = Flask(__name__)

app.secret_key = os.getenv("SECRET_KEY")
DATABASE_URL = os.getenv("DATABASE_URL")

if not app.secret_key:
    raise RuntimeError("SECRET_KEY is missing from .env")

if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL is missing from .env")


def get_db():
    return psycopg2.connect(
        DATABASE_URL,
        cursor_factory=RealDictCursor,
        sslmode="require"
    )


def init_db():
    conn = get_db()

    try:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(100) NOT NULL,
                    email VARCHAR(255) UNIQUE NOT NULL,
                    password TEXT NOT NULL
                )
            """)

            cur.execute("""
                CREATE TABLE IF NOT EXISTS skills (
                    id SERIAL PRIMARY KEY,
                    user_id INTEGER NOT NULL REFERENCES users(id),
                    skill_name VARCHAR(150) NOT NULL,
                    skill_type VARCHAR(20) NOT NULL
                        CHECK (skill_type IN ('Teach', 'Learn')),
                    description TEXT
                )
            """)

            cur.execute("""
                CREATE TABLE IF NOT EXISTS requests (
                    id SERIAL PRIMARY KEY,
                    skill_id INTEGER NOT NULL REFERENCES skills(id),
                    requester_id INTEGER NOT NULL REFERENCES users(id),
                    message TEXT,
                    status VARCHAR(20) DEFAULT 'Pending'
                        CHECK (status IN ('Pending', 'Accepted', 'Rejected'))
                )
            """)

            cur.execute("""
                CREATE INDEX IF NOT EXISTS idx_skills_user_id
                ON skills(user_id)
            """)

            cur.execute("""
                CREATE INDEX IF NOT EXISTS idx_requests_requester_id
                ON requests(requester_id)
            """)

        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


def login_required(route):
    @wraps(route)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            flash("Please login first.", "error")
            return redirect(url_for("login"))
        return route(*args, **kwargs)
    return wrapper


@app.route("/")
def home():
    conn = get_db()

    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT skills.*, users.name AS owner_name
                FROM skills
                JOIN users ON skills.user_id = users.id
                ORDER BY skills.id DESC
                LIMIT 6
            """)
            skills = cur.fetchall()
    finally:
        conn.close()

    return render_template("index.html", skills=skills)


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not name or not email or not password:
            flash("Please fill all fields.", "error")
            return redirect(url_for("register"))

        if len(password) < 6:
            flash("Password must contain at least 6 characters.", "error")
            return redirect(url_for("register"))

        conn = get_db()

        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO users (name, email, password)
                    VALUES (%s, %s, %s)
                    """,
                    (name, email, generate_password_hash(password))
                )

            conn.commit()
            flash("Account created. Please login.", "success")
            return redirect(url_for("login"))

        except IntegrityError:
            conn.rollback()
            flash("This email is already registered.", "error")

        finally:
            conn.close()

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        conn = get_db()

        try:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM users WHERE email = %s",
                    (email,)
                )
                user = cur.fetchone()
        finally:
            conn.close()

        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]

            flash("Welcome back!", "success")
            return redirect(url_for("dashboard"))

        flash("Invalid email or password.", "error")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("home"))


@app.route("/dashboard")
@login_required
def dashboard():
    conn = get_db()

    try:
        with conn.cursor() as cur:

            cur.execute("""
                SELECT * FROM skills
                WHERE user_id = %s
                ORDER BY id DESC
            """, (session["user_id"],))
            my_skills = cur.fetchall()

            cur.execute("""
                SELECT requests.*, skills.skill_name,
                       users.name AS requester_name
                FROM requests
                JOIN skills ON requests.skill_id = skills.id
                JOIN users ON requests.requester_id = users.id
                WHERE skills.user_id = %s
                ORDER BY requests.id DESC
            """, (session["user_id"],))
            incoming = cur.fetchall()

            cur.execute("""
                SELECT requests.*, skills.skill_name,
                       users.name AS owner_name
                FROM requests
                JOIN skills ON requests.skill_id = skills.id
                JOIN users ON skills.user_id = users.id
                WHERE requests.requester_id = %s
                ORDER BY requests.id DESC
            """, (session["user_id"],))
            outgoing = cur.fetchall()

        counts = {
            "skills": len(my_skills),
            "incoming": len(incoming),
            "pending": sum(
                1 for r in incoming if r["status"] == "Pending"
            )
        }

    finally:
        conn.close()

    return render_template(
        "dashboard.html",
        my_skills=my_skills,
        incoming=incoming,
        outgoing=outgoing,
        counts=counts
    )


@app.route("/skills")
def browse_skills():
    search = request.args.get("search", "").strip()
    pattern = f"%{search}%"

    conn = get_db()

    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT skills.*, users.name AS owner_name
                FROM skills
                JOIN users ON skills.user_id = users.id
                WHERE skills.skill_name ILIKE %s
                   OR COALESCE(skills.description, '') ILIKE %s
                ORDER BY skills.id DESC
            """, (pattern, pattern))

            skills = cur.fetchall()

    finally:
        conn.close()

    return render_template(
        "skills.html",
        skills=skills,
        search=search
    )


@app.route("/add-skill", methods=["POST"])
@login_required
def add_skill():
    skill_name = request.form.get("skill_name", "").strip()
    skill_type = request.form.get("skill_type", "")
    description = request.form.get("description", "").strip()

    if not skill_name or skill_type not in ("Teach", "Learn"):
        flash("Enter a skill name and choose Teach or Learn.", "error")
        return redirect(url_for("dashboard"))

    conn = get_db()

    try:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO skills
                (user_id, skill_name, skill_type, description)
                VALUES (%s, %s, %s, %s)
            """, (
                session["user_id"],
                skill_name,
                skill_type,
                description
            ))

        conn.commit()
        flash("Your skill has been added!", "success")

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()

    return redirect(url_for("dashboard"))


@app.route("/request/<int:skill_id>", methods=["POST"])
@login_required
def send_request(skill_id):
    message = request.form.get("message", "").strip()
    conn = get_db()

    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT * FROM skills WHERE id = %s",
                (skill_id,)
            )
            skill = cur.fetchone()

            if not skill:
                flash("Skill not found.", "error")
                return redirect(url_for("browse_skills"))

            if skill["user_id"] == session["user_id"]:
                flash("You cannot request your own skill.", "error")
                return redirect(url_for("browse_skills"))

            cur.execute("""
                SELECT id FROM requests
                WHERE skill_id = %s AND requester_id = %s
            """, (skill_id, session["user_id"]))

            existing = cur.fetchone()

            if existing:
                flash("You have already requested this skill.", "error")
            else:
                cur.execute("""
                    INSERT INTO requests
                    (skill_id, requester_id, message)
                    VALUES (%s, %s, %s)
                """, (skill_id, session["user_id"], message))

                conn.commit()
                flash("Learning request sent!", "success")

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()

    return redirect(url_for("browse_skills"))


@app.route("/request-status/<int:request_id>/<status>", methods=["POST"])
@login_required
def update_request(request_id, status):
    if status not in ("Accepted", "Rejected"):
        flash("Invalid request status.", "error")
        return redirect(url_for("dashboard"))

    conn = get_db()

    try:
        with conn.cursor() as cur:
            cur.execute("""
                UPDATE requests
                SET status = %s
                WHERE id = %s
                AND skill_id IN (
                    SELECT id FROM skills WHERE user_id = %s
                )
                RETURNING id
            """, (status, request_id, session["user_id"]))

            updated = cur.fetchone()

        if updated:
            conn.commit()
            flash(f"Request {status.lower()}.", "success")
        else:
            conn.rollback()
            flash("You are not allowed to update this request.", "error")

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()

    return redirect(url_for("dashboard"))


# Create database tables when application starts
init_db()


if __name__ == "__main__":
    app.run(debug=True)
