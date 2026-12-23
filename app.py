
from flask import Flask, render_template, request, redirect, url_for, abort
import sqlite3
import json
import os
from pathlib import Path

app = Flask(__name__)

# Render persistent disk path, or local development path
DATABASE = Path(
    os.environ.get(
        "DATABASE_PATH",
        str(Path(__file__).parent / "submissions.db")
    )
)

DATABASE.parent.mkdir(parents=True, exist_ok=True)


def get_db():
    return sqlite3.connect(DATABASE)


def init_db():
    with get_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS submissions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                package TEXT NOT NULL,
                form_data TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)


init_db()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/options")
def options():
    return render_template("options.html")


@app.route("/contact/<package>", methods=["GET", "POST"])
def contact(package):

    if package not in ["good", "better", "best"]:
        abort(404)

    if request.method == "POST":

        # Collect every submitted input field
        data = request.form.to_dict()

        email = data.get("email", "").strip()
        phone = data.get("phone", "").strip()

        if not email or not phone:
            return "Email and phone are required.", 400

        # Convert all form fields into JSON
        form_json = json.dumps(data)

        # Save submission
        with get_db() as db:
            cursor = db.execute("""
                INSERT INTO submissions (package, form_data)
                VALUES (?, ?)
            """, (package, form_json))

            submission_id = cursor.lastrowid

        # Avoid printing personal information in production logs
        print(f"New submission received. ID: {submission_id}, "
              f"Package: {package}", flush=True)

        return redirect(url_for("success"))

    return render_template("contact.html", package=package)


@app.route("/success")
def success():
    return render_template("success.html")


if __name__ == "__main__":
    app.run()
