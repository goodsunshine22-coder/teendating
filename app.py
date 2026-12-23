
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


# Database connection
def get_db_connection():
    database_url = os.environ.get("DATABASE_URL")

    if not database_url:
        raise RuntimeError("DATABASE_URL environment variable is missing")

    return psycopg.connect(database_url)


# Save submissions to Neon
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


# Home page
@app.route("/")
def home():
    return render_template("index.html")


# Package selection page
@app.route("/options")
def options():
    return render_template("options.html")


# Contact form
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


# Success page
@app.route("/success")
def success():
    return render_template("success.html")


if __name__ == "__main__":
    app.run(debug=False)
