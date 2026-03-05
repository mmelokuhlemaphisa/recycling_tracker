from flask import session
from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3
from flask_bcrypt import Bcrypt

app = Flask(__name__)
app.secret_key = "recycling_secret"

bcrypt = Bcrypt(app)


# DATABASE CONNECTION
def get_db():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn


# LANDING PAGE
@app.route("/")
def landing():
    return render_template("landing.html")


# REGISTER PAGE
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        hashed_password = bcrypt.generate_password_hash(
            password).decode("utf-8")

        conn = get_db()
        conn.execute(
            "INSERT INTO users (name,email,password) VALUES (?,?,?)",
            (name, email, hashed_password),
        )
        conn.commit()
        conn.close()

        return redirect(url_for("login"))

    return render_template("register.html")


# LOGIN PAGE
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        conn = get_db()
        user = conn.execute(
            "SELECT * FROM users WHERE email = ?", (email,)
        ).fetchone()

        conn.close()

        if user and bcrypt.check_password_hash(user["password"], password):

            session["user_id"] = user["id"]
            session["name"] = user["name"]
            session["role"] = user["role"]

            if user["role"] == "admin":
                return redirect(url_for("admin_dashboard"))

            return redirect(url_for("dashboard"))

    return render_template("login.html")


# USER DASHBOARD


@app.route("/dashboard")
def dashboard():

    # user_id = session["user_id"]

    # conn = sqlite3.connect("database.db")
    # conn.row_factory = sqlite3.Row
    # cursor = conn.cursor()

    # user = cursor.execute(
    #     "SELECT * FROM users WHERE id=?",
    #     (user_id,)
    # ).fetchone()

    # logs = cursor.execute(
    #     "SELECT * FROM submissions WHERE user_id=? ORDER BY id DESC LIMIT 5",
    #     (user_id,)
    # ).fetchall()

    # total_entries = cursor.execute(
    #     "SELECT COUNT(*) FROM submissions WHERE user_id=?",
    #     (user_id,)
    # ).fetchone()[0]

    # conn.close()

    return render_template(
        "dashboard.html", user={}
    )


# ADMIN DASHBOARD
@app.route("/admin")
def admin_dashboard():

    if "user_id" not in session or session["role"] != "admin":
        return redirect(url_for("login"))

    return render_template("admin_dashboard.html")


# LOGOUT
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("landing"))

# LOG RECYCLING ACTIVITY


@app.route("/log", methods=["GET", "POST"])
def log_activity():

    if request.method == "POST":

        user_id = session["user_id"]

        material = request.form["material"]
        weight = request.form["weight"]
        description = request.form["description"]

        points = float(weight) * 10

        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO submissions (user_id, material, weight, points, status) VALUES (?,?,?,?,?)",
            (user_id, material, weight, points, "pending")
        )

        conn.commit()
        conn.close()

        return redirect("/dashboard")

    return render_template("log.html")


if __name__ == "__main__":
    app.run(debug=True)
