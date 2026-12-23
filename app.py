from flask import Flask, render_template, request, redirect, url_for, abort

app = Flask(__name__)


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

        email = request.form.get("email")
        phone = request.form.get("phone")

        print(f"""
-----------------------------
New Submission
-----------------------------
Package : {package}
Email   : {email}
Phone   : {phone}
-----------------------------
""", flush=True)

        return redirect(url_for("success"))

    return render_template("contact.html", package=package)


@app.route("/success")
def success():
    return render_template("success.html")


if __name__ == "__main__":
    app.run(debug=True)
