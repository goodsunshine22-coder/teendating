
import os
import json
import psycopg

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    abort
)

app = Flask(__name__)


def get_db_connection():
    database_url = os.environ.get("DATABASE_URL")

    if not database_url:
        raise RuntimeError("DATABASE_URL environment variable is missing")

    return psycopg.connect(database_url)


def save_submission(package, data):
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO submissions (package, form_data, confirmed)
                VALUES (%s, %s::jsonb, FALSE)
                RETURNING id
                """,
                (package, json.dumps(data))
            )
            return cur.fetchone()[0]


def confirm_submission(submission_id, username, password):
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE submissions
                SET demo_username = %s, confirmed = TRUE, demo_pass = %s
                WHERE id = %s AND confirmed = FALSE
                """,
                (username, submission_id, demo_pass)
            )
            return cur.rowcount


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

        submission_id = save_submission(package, data)

        return redirect(url_for(
            "confirm",
            submission_id=submission_id
        ))

    return render_template("contact.html", package=package)


@app.route("/confirm/<int:submission_id>", methods=["GET", "POST"])
def confirm(submission_id):
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not username or not password:
            return render_template(
                "confirm.html",
                error="Please enter both fields.",
                submission_id=submission_id
            )

        updated = confirm_submission(submission_id, username, password)

        if not updated:
            abort(404)

        return redirect(url_for("success"))

    return render_template(
        "confirm.html",
        submission_id=submission_id
    )


@app.route("/success")
def success():
    return render_template("success.html")


if __name__ == "__main__":
    app.run(debug=False)
