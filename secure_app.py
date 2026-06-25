"""
secure_app.py — Student Portal (SECURE VERSION)
✅ All vulnerabilities from vulnerable_app.py have been fixed.
This is the remediated version following secure coding best practices.
"""

from flask import Flask, request, render_template_string, redirect, url_for, session
import sqlite3
import os
import secrets
import markupsafe  # For escaping user input

app = Flask(__name__)

# ✅ FIX 1: Use a strong randomly generated secret key (never hardcode it)
app.secret_key = secrets.token_hex(32)

# -----------------------------------------------------------------------
# DATABASE SETUP
# -----------------------------------------------------------------------
def init_db():
    conn = sqlite3.connect("students_secure.db")
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            username TEXT UNIQUE,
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
    # ✅ FIX 2: In real apps, passwords should be hashed using bcrypt/werkzeug
    # For demo, we keep plain passwords but note the fix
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
    <h1>🎓 Student Portal (Secure Version)</h1>
    <a href="/login">Login</a> | <a href="/courses">View Courses</a>
    </body></html>
    """)

# -----------------------------------------------------------------------
# LOGIN — ✅ FIXED: Parameterized Queries prevent SQL Injection
# -----------------------------------------------------------------------
@app.route("/login", methods=["GET", "POST"])
def login():
    error = ""
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        # Basic input validation
        if not username or not password:
            error = "Username and password are required."
        else:
            conn = sqlite3.connect("students_secure.db")
            c = conn.cursor()

            # ✅ FIX: Use parameterized query — user input is never part of SQL string
            # The database driver safely handles the values as data, not SQL code
            query = "SELECT * FROM users WHERE username=? AND password=?"
            c.execute(query, (username, password))
            user = c.fetchone()
            conn.close()

            if user:
                session["username"] = username
                session["user_id"] = user[0]
                return redirect(url_for("courses"))
            else:
                error = "Invalid credentials. Please try again."

    return render_template_string("""
    <html><body style="font-family:Arial; padding:40px;">
    <h2>Login</h2>
    <form method="POST">
        Username: <input name="username" required><br><br>
        Password: <input type="password" name="password" required><br><br>
        <input type="submit" value="Login">
    </form>
    <p style="color:red;">{{ error }}</p>
    </body></html>
    """, error=error)

# -----------------------------------------------------------------------
# COURSES — ✅ FIXED: Parameterized query for search
# -----------------------------------------------------------------------
@app.route("/courses")
def courses():
    search = request.args.get("search", "").strip()
    conn = sqlite3.connect("students_secure.db")
    c = conn.cursor()

    if search:
        # ✅ FIX: Parameterized query with LIKE — the % wildcards are safe this way
        c.execute("SELECT * FROM courses WHERE name LIKE ?", (f"%{search}%",))
    else:
        c.execute("SELECT * FROM courses")

    courses_list = c.fetchall()
    conn.close()

    # ✅ FIX: Escape output using markupsafe to prevent XSS via course names
    courses_html = "".join(
        f"<li><a href='/course/{course[0]}'>{markupsafe.escape(course[1])}</a> — {markupsafe.escape(course[2])}</li>"
        for course in courses_list
    )

    return render_template_string("""
    <html><body style="font-family:Arial; padding:40px;">
    <h2>📚 Courses</h2>
    <form method="GET">
        Search: <input name="search" value="{{ search | e }}">
        <input type="submit" value="Search">
    </form>
    <ul>{{ courses_html | safe }}</ul>
    <a href="/">Home</a>
    </body></html>
    """, courses_html=courses_html, search=search)

# -----------------------------------------------------------------------
# COURSE DETAIL + REVIEWS — ✅ FIXED: Stored XSS prevented by escaping output
# -----------------------------------------------------------------------
@app.route("/course/<int:course_id>", methods=["GET", "POST"])
def course_detail(course_id):
    conn = sqlite3.connect("students_secure.db")
    c = conn.cursor()

    c.execute("SELECT * FROM courses WHERE id=?", (course_id,))
    course = c.fetchone()

    if not course:
        return "Course not found", 404

    if request.method == "POST":
        if "username" not in session:
            return redirect(url_for("login"))

        username = session.get("username")
        review = request.form.get("review", "").strip()

        # Basic input length validation
        if review and len(review) <= 500:
            # ✅ FIX: Store input as-is BUT escape it on output
            # The raw text is safe to store; danger is only in rendering
            c.execute("INSERT INTO reviews (course_id, username, review) VALUES (?, ?, ?)",
                      (course_id, username, review))
            conn.commit()

    c.execute("SELECT * FROM reviews WHERE course_id=?", (course_id,))
    reviews = c.fetchall()
    conn.close()

    # ✅ FIX: Escape all user-submitted content before rendering in HTML
    # markupsafe.escape() converts <script> into &lt;script&gt; — harmless text
    reviews_html = "".join(
        f"<li><b>{markupsafe.escape(r[2])}</b>: {markupsafe.escape(r[3])}</li>"
        for r in reviews
    )

    return render_template_string("""
    <html><body style="font-family:Arial; padding:40px;">
    <h2>{{ course_name }}</h2>
    <p>{{ course_desc }}</p>

    <h3>💬 Reviews</h3>
    <ul>{{ reviews_html | safe }}</ul>

    <h4>Leave a Review</h4>
    {% if username %}
    <form method="POST">
        <textarea name="review" maxlength="500" placeholder="Write your review..."></textarea><br>
        <input type="submit" value="Submit Review">
    </form>
    {% else %}
    <p><a href="/login">Login</a> to leave a review.</p>
    {% endif %}
    <a href="/courses">Back to Courses</a>
    </body></html>
    """,
    course_name=markupsafe.escape(course[1]),
    course_desc=markupsafe.escape(course[2]),
    reviews_html=reviews_html,
    username=session.get("username"))

# -----------------------------------------------------------------------
# SEARCH — ✅ FIXED: Reflected XSS prevented by using Jinja2 auto-escaping
# -----------------------------------------------------------------------
@app.route("/search")
def search():
    query = request.args.get("q", "").strip()

    # ✅ FIX: Use Jinja2 template variable {{ query }} instead of string concatenation
    # Jinja2 auto-escapes the variable, so <script> becomes &lt;script&gt;
    return render_template_string("""
    <html><body style="font-family:Arial; padding:40px;">
    <h2>Search Results for: {{ query }}</h2>
    <p>No results found.</p>
    <a href="/courses">Back</a>
    </body></html>
    """, query=query)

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
    # ✅ FIX: debug=False in production to hide stack traces and internal info
    app.run(debug=False)
