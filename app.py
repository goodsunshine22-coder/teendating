
from flask import Flask, render_template, request, redirect, url_for, abort, send_file
import json
import os
from pathlib import Path
from datetime import datetime, timezone
from threading import Lock

app = Flask(__name__)

DATA_FILE = Path("submissions.txt")
file_lock = Lock()


def save_submission(package, data):
        submission = {
            "package": package,
            "form_data": data,
            "created_at": datetime.now(timezone.utc).isoformat()
        }

        with DATA_FILE.open("a", encoding="utf-8") as file:
            file.write(json.dumps(submission, indent=4))
            file.write("\n\n")
        return True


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

