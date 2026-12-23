
import os
import json
import psycopg

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    abort,
    session
)

app = Flask(__name__)
app.secret_key = os.environ["SECRET_KEY"]


def get_db_connection():
    database_url = os.environ.get("DATABASE_URL")

    if not database_url:
        raise RuntimeError("DATABASE_URL environment variable is missing")

    return psycopg.connect(database_url)


def save_submission(package, data, username):
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO submissions (package, form_data, demo_username)
                VALUES (%s, %s::jsonb, %s)
                RETURNING id
                """,
                (package, json.dumps(data), username)
            )

            submission_id = cur.fetchone()[0]

    return submission_id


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
        session["pending_submission"] = {
            "package": package,
            "data": request.form.to_dict()
        }

        return redirect(url_for("confirm"))

    return render_template("contact.html", package=package)


@app.route("/confirm", methods=["GET", "POST"])
def confirm():
    pending = session.get("pending_submission")

    if not pending:
        return redirect(url_for("home"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not username or not password:
            return render_template(
                "confirm.html",
                error="Please enter both fields."
            )

        submission_id = save_submission(
            pending["package"],
            pending["data"],
            username
        )

        session.pop("pending_submission", None)

        print(f"Submission saved: {submission_id}", flush=True)

        return redirect(url_for("success"))

    return render_template("confirm.html")


@app.route("/success")
def success():
    return render_template("success.html")


if __name__ == "__main__":
    app.run(debug=False)

