from flask import Flask, render_template, request, redirect, url_for, abort
import sqlite3
from pathlib import Path

app = Flask(__name__)

DATABASE = Path(__file__).parent / "submissions.db"


def get_db():
    return sqlite3.connect(DATABASE)


def init_db():
    with get_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS submissions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                package TEXT NOT NULL,
                email TEXT NOT NULL,
                phone TEXT NOT NULL,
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

        email = request.form.get("email", "").strip()
        phone = request.form.get("phone", "").strip()

        if not email or not phone:
            return "All fields are required.", 400

        with get_db() as db:
            db.execute("""
                INSERT INTO submissions (package, email, phone)
                VALUES (?, ?, ?)
            """, (package, email, phone))

        print("\n-----------------------------")
        print("New submission")
        print("-----------------------------")
        print(f"Package : {package}")
        print(f"Email   : {email}")
        print(f"Phone   : {phone}")
        print("-----------------------------\n", flush=True)

        return redirect(url_for("success"))

    return render_template("contact.html", package=package)


@app.route("/success")
def success():
    return render_template("success.html")


if __name__ == "__main__":
    app.run(debug=False)
