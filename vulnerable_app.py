"""
vulnerable_app.py — Student Portal (VULNERABLE VERSION)
⚠️ WARNING: This code is intentionally insecure for educational purposes.
DO NOT deploy this in production.
"""

from flask import Flask, request, render_template_string, redirect, url_for, session
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "secret123"  # ❌ VULNERABILITY: Hardcoded weak secret key

# -----------------------------------------------------------------------
# DATABASE SETUP
# -----------------------------------------------------------------------
def init_db():
    conn = sqlite3.connect("students.db")
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            username TEXT,
            password TEXT
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS courses (
            id INTEGER PRIMARY KEY,
            name TEXT,
            description TEXT
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY,
            course_id INTEGER,
            username TEXT,
            review TEXT
        )
    """)

    # Sample data
    c.execute("INSERT OR IGNORE INTO users VALUES (1, 'admin', 'admin123')")
    c.execute("INSERT OR IGNORE INTO users VALUES (2, 'arunika', 'pass456')")
    c.execute("INSERT OR IGNORE INTO courses VALUES (1, 'Python Basics', 'Learn Python from scratch')")
    c.execute("INSERT OR IGNORE INTO courses VALUES (2, 'Cybersecurity 101', 'Intro to ethical hacking')")
    c.execute("INSERT OR IGNORE INTO courses VALUES (3, 'Web Development', 'HTML, CSS and Flask')")

    conn.commit()
    conn.close()

# -----------------------------------------------------------------------
# HOME PAGE
# -----------------------------------------------------------------------
@app.route("/")
def home():
    return render_template_string("""
    <html><body style="font-family:Arial; padding:40px;">
    <h1>🎓 Student Portal</h1>
    <a href="/login">Login</a> | <a href="/courses">View Courses</a>
    </body></html>
    """)

# -----------------------------------------------------------------------
# LOGIN — ❌ SQL INJECTION VULNERABILITY
# -----------------------------------------------------------------------
@app.route("/login", methods=["GET", "POST"])
def login():
    error = ""
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("students.db")
        c = conn.cursor()

        # ❌ VULNERABILITY: User input is directly inserted into SQL query
        # Attacker can type:  ' OR '1'='1  as username to bypass login
        query = f"SELECT * FROM users WHERE username='{username}' AND password='{password}'"
        c.execute(query)
        user = c.fetchone()
        conn.close()

        if user:
            session["username"] = username
            return redirect(url_for("courses"))
        else:
            error = "Invalid credentials"

    return render_template_string("""
    <html><body style="font-family:Arial; padding:40px;">
    <h2>Login</h2>
    <form method="POST">
        Username: <input name="username"><br><br>
        Password: <input type="password" name="password"><br><br>
        <input type="submit" value="Login">
    </form>
    <p style="color:red;">{{ error }}</p>
    <p><small>💡 Try entering: <code>' OR '1'='1</code> as username to exploit SQL Injection</small></p>
    </body></html>
    """, error=error)

# -----------------------------------------------------------------------
# COURSES — ❌ SQL INJECTION IN SEARCH
# -----------------------------------------------------------------------
@app.route("/courses")
def courses():
    search = request.args.get("search", "")
    conn = sqlite3.connect("students.db")
    c = conn.cursor()

    if search:
        # ❌ VULNERABILITY: Search input directly embedded in SQL
        # Attacker can type: ' OR '1'='1 to retrieve all rows
        query = f"SELECT * FROM courses WHERE name LIKE '%{search}%'"
        c.execute(query)
    else:
        c.execute("SELECT * FROM courses")

    courses_list = c.fetchall()
    conn.close()

    courses_html = "".join(
        f"<li><a href='/course/{c[0]}'>{c[1]}</a> — {c[2]}</li>"
        for c in courses_list
    )

    return render_template_string("""
    <html><body style="font-family:Arial; padding:40px;">
    <h2>📚 Courses</h2>
    <form method="GET">
        Search: <input name="search" value="{{ search }}">
        <input type="submit" value="Search">
    </form>
    <ul>{{ courses_html | safe }}</ul>
    <a href="/">Home</a>
    </body></html>
    """, courses_html=courses_html, search=search)

# -----------------------------------------------------------------------
# COURSE DETAIL + REVIEWS — ❌ STORED XSS VULNERABILITY
# -----------------------------------------------------------------------
@app.route("/course/<int:course_id>", methods=["GET", "POST"])
def course_detail(course_id):
    conn = sqlite3.connect("students.db")
    c = conn.cursor()

    c.execute("SELECT * FROM courses WHERE id=?", (course_id,))
    course = c.fetchone()

    if request.method == "POST":
        username = session.get("username", "anonymous")
        review = request.form["review"]

        # ❌ VULNERABILITY: Review is stored as-is without sanitization
        # Attacker can submit: <script>alert('XSS Attack!')</script>
        c.execute("INSERT INTO reviews (course_id, username, review) VALUES (?, ?, ?)",
                  (course_id, username, review))
        conn.commit()

    c.execute("SELECT * FROM reviews WHERE course_id=?", (course_id,))
    reviews = c.fetchall()
    conn.close()

    # ❌ VULNERABILITY: Reviews are rendered with | safe — raw HTML is injected into page
    reviews_html = "".join(
        f"<li><b>{r[2]}</b>: {r[3]}</li>"
        for r in reviews
    )

    return render_template_string("""
    <html><body style="font-family:Arial; padding:40px;">
    <h2>{{ course[1] }}</h2>
    <p>{{ course[2] }}</p>

    <h3>💬 Reviews</h3>
    <ul>{{ reviews_html | safe }}</ul>

    <h4>Leave a Review</h4>
    <form method="POST">
        <textarea name="review" placeholder="Write your review... try: &lt;script&gt;alert('XSS')&lt;/script&gt;"></textarea><br>
        <input type="submit" value="Submit Review">
    </form>
    <p><small>⚠️ Try submitting: <code>&lt;script&gt;alert('XSS')&lt;/script&gt;</code></small></p>
    <a href="/courses">Back to Courses</a>
    </body></html>
    """, course=course, reviews_html=reviews_html)

# -----------------------------------------------------------------------
# REFLECTED XSS — ❌ SEARCH RESULTS PAGE
# -----------------------------------------------------------------------
@app.route("/search")
def search():
    query = request.args.get("q", "")

    # ❌ VULNERABILITY: User input reflected directly into HTML without escaping
    # Attacker can craft URL: /search?q=<script>alert('Reflected XSS')</script>
    return render_template_string("""
    <html><body style="font-family:Arial; padding:40px;">
    <h2>Search Results for: """ + query + """</h2>
    <p>No results found.</p>
    <a href="/courses">Back</a>
    </body></html>
    """)

# -----------------------------------------------------------------------
# LOGOUT
# -----------------------------------------------------------------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))

# -----------------------------------------------------------------------
# RUN
# -----------------------------------------------------------------------
if __name__ == "__main__":
    init_db()
    app.run(debug=True)  # ❌ VULNERABILITY: debug=True exposes stack traces in production
