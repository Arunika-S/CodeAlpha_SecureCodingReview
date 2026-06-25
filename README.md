# 🔐 Secure Coding Review — Student Portal (Python Flask)

**CodeAlpha Cybersecurity Internship | Task 3**

![Python](https://img.shields.io/badge/Python-3.x-blue?logo=python)
![Flask](https://img.shields.io/badge/Flask-Web%20Framework-black?logo=flask)
![Security](https://img.shields.io/badge/Security-Audit-red?logo=shieldsdotio)
![Status](https://img.shields.io/badge/Status-Completed-brightgreen)

---

## 📌 Project Overview

This project demonstrates a **Secure Coding Review** performed on a Python Flask-based **Student Portal** web application.

The application was first written in a **deliberately vulnerable** form, then audited to identify security flaws, and finally **remediated** using secure coding best practices. This mirrors a real-world security audit workflow.

---

## 🚨 Vulnerabilities Identified & Fixed

| # | Vulnerability | Severity | Status |
|---|---|---|---|
| 1 | SQL Injection — Login Bypass | 🔴 Critical | ✅ Fixed |
| 2 | SQL Injection — Course Search | 🔴 High | ✅ Fixed |
| 3 | Stored XSS — Course Reviews | 🟠 High | ✅ Fixed |
| 4 | Reflected XSS — Search Results | 🟠 High | ✅ Fixed |
| 5 | Hardcoded Weak Secret Key | 🟡 Medium | ✅ Fixed |
| 6 | Debug Mode Enabled | 🟡 Medium | ✅ Fixed |

---

## 📁 Project Structure

```
CodeAlpha_SecureCodingReview/
│
├── vulnerable_app.py       # ⚠️ Intentionally vulnerable Flask app
├── secure_app.py           # ✅ Remediated secure version
├── findings_report.md      # 📄 Full audit report with exploits & fixes
└── README.md               # 📘 This file
```

---

## ⚙️ How to Run

### Prerequisites
```bash
pip install flask markupsafe
```

### Run the Vulnerable Version (for learning only)
```bash
python vulnerable_app.py
```
Visit: `http://127.0.0.1:5000`

> ⚠️ **Warning:** The vulnerable app is intentionally insecure. Run it only in a local/isolated environment. Never deploy it publicly.

### Run the Secure Version
```bash
python secure_app.py
```
Visit: `http://127.0.0.1:5000`

---

## 🧪 How to Test the Vulnerabilities (Vulnerable App Only)

### 1️⃣ SQL Injection — Login Bypass
1. Go to `http://127.0.0.1:5000/login`
2. Enter `' OR '1'='1` as the username
3. Enter anything as the password
4. You will be logged in **without valid credentials**

### 2️⃣ SQL Injection — Course Search
1. Go to `http://127.0.0.1:5000/courses`
2. Search for: `' OR '1'='1`
3. All courses are returned regardless of the search term

### 3️⃣ Stored XSS — Reviews
1. Go to any course page
2. Submit this as a review:
   ```html
   <script>alert('XSS Attack!')</script>
   ```
3. The script executes every time the page loads

### 4️⃣ Reflected XSS — Search URL
Open this URL in a browser:
```
http://127.0.0.1:5000/search?q=<script>alert('Reflected XSS')</script>
```

---

## 🛡️ Key Fixes Applied (Secure Version)

| Vulnerability | Fix Applied |
|---|---|
| SQL Injection | Parameterized queries using `?` placeholders |
| Stored XSS | `markupsafe.escape()` on all user-supplied output |
| Reflected XSS | Jinja2 template variables `{{ }}` instead of string concatenation |
| Hardcoded Secret | `secrets.token_hex(32)` for cryptographically strong key |
| Debug Mode | `app.run(debug=False)` |

---

## 📚 Secure Coding Best Practices Learned

- ✅ Always use **parameterized queries** — never format SQL with user input
- ✅ Always **escape output** — never render user content as raw HTML
- ✅ **Validate all inputs** — check type, length, and format
- ✅ Never **hardcode credentials or secrets** — use environment variables
- ✅ Disable **debug mode** in production environments
- ✅ **Hash passwords** using `werkzeug.security` or `bcrypt`
- ✅ Follow the **OWASP Top 10** as a security reference

---

## 🔗 References

- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [CWE-89: SQL Injection](https://cwe.mitre.org/data/definitions/89.html)
- [CWE-79: Cross-Site Scripting](https://cwe.mitre.org/data/definitions/79.html)
- [Flask Security Guide](https://flask.palletsprojects.com/en/stable/security/)
- [Markupsafe Documentation](https://markupsafe.palletsprojects.com/)

---

## 👩‍💻 Author

**Arunika S**  
Cybersecurity Intern @ CodeAlpha  
[LinkedIn](#) | [GitHub](#)

---

*This project was completed as part of the CodeAlpha Cybersecurity Internship Program — Task 3: Secure Coding Review.*
