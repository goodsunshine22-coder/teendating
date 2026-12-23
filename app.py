
from flask import Flask, render_template, request, redirect, url_for, abort, send_file
import json
import os
from pathlib import Path
from datetime import datetime, timezone
from threading import Lock

app = Flask(__name__)

DATA_FILE = Path("submissions.txt")
file_lock = Lock()


def get_db_connection():
    return psycopg.connect(os.environ["DATABASE_URL"])


def save_submission(package, data):
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO submissions (package, form_data)
                VALUES (%s, %s::jsonb)
                RETURNING id
                """,
                (package, json.dumps(data))
            )

            submission_id = cur.fetchone()[0]

    return submission_id


@app.route("/contact/<package>", methods=["GET", "POST"])
def contact(package):

    if package not in ["good", "better", "best"]:
        abort(404)

    if request.method == "POST":

        data = request.form.to_dict()

        submission_id = save_submission(package, data)

        print(f"Submission saved: {submission_id}", flush=True)

        return redirect(url_for("success"))

    return render_template("contact.html", package=package)


@app.route("/success")
def success():
    return render_template("success.html")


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

        data = request.form.to_dict()

        #if not data.get("email", "").strip():
          #  return "Email is required.", 400

        # if not data.get("phone", "").strip():
            # return "Phone number is required.", 400

        submission_id = save_submission(package, data)

        print(f"Submission saved: {submission_id}", flush=True)

        return redirect(url_for("success"))

    return render_template("contact.html", package=package)


@app.route("/success")
def success():
    return render_template("success.html")

@app.route("/download-submissions")
def download_submissions():
    if not DATA_FILE.exists():
        return "No submissions found", 404

    return send_file(
        DATA_FILE,
        as_attachment=True,
        download_name="submissions.txt"
    )

if __name__ == "__main__":
    app.run()

