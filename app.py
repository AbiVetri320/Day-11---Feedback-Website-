
from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3

app = Flask(__name__)
app.secret_key = "feedback-demo-key"

# Database connection
def get_db_connection():
    conn = sqlite3.connect("feedback.db")
    conn.row_factory = sqlite3.Row
    return conn


# Create database table
def create_table():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            rating INTEGER NOT NULL,
            message TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# Homepage
@app.route("/")
def home():
    return render_template("index.html")


# Submit feedback
@app.route("/submit", methods=["POST"])
def submit_feedback():

    name = request.form["name"].strip()
    email = request.form["email"].strip()
    rating = request.form["rating"]
    message = request.form["message"].strip()

    if not name or not email or not message:
        flash("Please fill in all the fields.")
        return redirect(url_for("home"))

    try:
        rating = int(rating)
        if rating < 1 or rating > 5:
            raise ValueError
    except ValueError:
        flash("Please select a valid rating.")
        return redirect(url_for("home"))

    conn = get_db_connection()

    conn.execute(
        "INSERT INTO feedback (name, email, rating, message) VALUES (?, ?, ?, ?)",
        (name, email, rating, message)
    )

    conn.commit()
    conn.close()

    flash("Thank you! Your feedback has been submitted.")

    return redirect(url_for("home"))


# Admin page
@app.route("/admin")
def admin():

    conn = get_db_connection()

    feedbacks = conn.execute(
        "SELECT * FROM feedback ORDER BY id DESC"
    ).fetchall()

    conn.close()

    return render_template("admin.html", feedbacks=feedbacks)


if __name__ == "__main__":
    create_table()
    app.run(debug=True)
