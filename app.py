from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash,
    jsonify
)

import sqlite3
from functools import wraps
from datetime import datetime
from pathlib import Path


# ============================================================
# APP CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "eduai.db"

app = Flask(__name__)

app.secret_key = "eduai-hackathon-secret-key-2026"


# ============================================================
# DATABASE
# ============================================================

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():

    conn = get_db()

    conn.executescript("""
    
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        role TEXT NOT NULL,
        full_name TEXT NOT NULL,
        email TEXT DEFAULT ''
    );

    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        roll_no TEXT,
        course TEXT,
        year TEXT,
        attendance REAL DEFAULT 0,
        marks REAL DEFAULT 0,
        assignments INTEGER DEFAULT 0,
        total_assignments INTEGER DEFAULT 10,
        FOREIGN KEY(user_id) REFERENCES users(id)
    );

    CREATE TABLE IF NOT EXISTS announcements (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        message TEXT NOT NULL,
        created_at TEXT NOT NULL
    );

    """)

    # --------------------------------------------------------
    # DEMO USERS
    # --------------------------------------------------------

    demo_users = [

        (
            "admin",
            "admin123",
            "admin",
            "Administrator",
            "admin@eduai.local"
        ),

        (
            "teacher",
            "teacher123",
            "teacher",
            "Dr. Priya Sharma",
            "teacher@eduai.local"
        ),

        (
            "student",
            "student123",
            "student",
            "Arun Kumar",
            "student@eduai.local"
        )

    ]

    for user in demo_users:

        conn.execute(
            """
            INSERT OR IGNORE INTO users
            (
                username,
                password,
                role,
                full_name,
                email
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            user
        )

    # --------------------------------------------------------
    # DEMO STUDENT
    # --------------------------------------------------------

    student_user = conn.execute(
        """
        SELECT id
        FROM users
        WHERE username = ?
        """,
        ("student",)
    ).fetchone()

    if student_user:

        existing_student = conn.execute(
            """
            SELECT id
            FROM students
            WHERE user_id = ?
            """,
            (student_user["id"],)
        ).fetchone()

        if not existing_student:

            conn.execute(
                """
                INSERT INTO students
                (
                    user_id,
                    roll_no,
                    course,
                    year,
                    attendance,
                    marks,
                    assignments,
                    total_assignments
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    student_user["id"],
                    "CS2026-001",
                    "B.Tech Computer Science",
                    "3rd Year",
                    88,
                    82,
                    8,
                    10
                )
            )

    # --------------------------------------------------------
    # ANNOUNCEMENTS
    # --------------------------------------------------------

    announcement_count = conn.execute(
        """
        SELECT COUNT(*) AS count
        FROM announcements
        """
    ).fetchone()["count"]

    if announcement_count == 0:

        today = datetime.now().strftime("%d %b %Y")

        conn.execute(
            """
            INSERT INTO announcements
            (
                title,
                message,
                created_at
            )
            VALUES (?, ?, ?)
            """,
            (
                "🤖 AI Academic Intelligence is Live",
                "Use the AI dashboard to analyze academic performance and identify students who need support.",
                today
            )
        )

        conn.execute(
            """
            INSERT INTO announcements
            (
                title,
                message,
                created_at
            )
            VALUES (?, ?, ?)
            """,
            (
                "📝 Internal Assessment",
                "Students should complete all pending assignments before the examination.",
                today
            )
        )

        conn.execute(
            """
            INSERT INTO announcements
            (
                title,
                message,
                created_at
            )
            VALUES (?, ?, ?)
            """,
            (
                "🎓 Academic Session",
                "New academic courses and learning resources are now available.",
                today
            )
        )

    conn.commit()
    conn.close()


# ============================================================
# AUTHENTICATION HELPERS
# ============================================================

def login_required(view):

    @wraps(view)
    def wrapped(*args, **kwargs):

        if "user_id" not in session:

            flash(
                "Please login to access the portal.",
                "error"
            )

            return redirect(url_for("login"))

        return view(*args, **kwargs)

    return wrapped


def role_required(required_role):

    def decorator(view):

        @wraps(view)
        def wrapped(*args, **kwargs):

            if "user_id" not in session:

                return redirect(
                    url_for("login")
                )

            if session.get("role") != required_role:

                flash(
                    "You do not have permission to access this page.",
                    "error"
                )

                return redirect(
                    url_for("dashboard")
                )

            return view(*args, **kwargs)

        return wrapped

    return decorator


# ============================================================
# 🌐 PUBLIC HOME PAGE
# ============================================================

@app.route("/")
def home():

    return render_template(
        "home.html"
    )


# ============================================================
# 🔐 LOGIN
# ============================================================

@app.route(
    "/login",
    methods=["GET", "POST"]
)
def login():

    if request.method == "POST":

        username = request.form.get(
            "username",
            ""
        ).strip()

        password = request.form.get(
            "password",
            ""
        )

        if not username or not password:

            flash(
                "Please enter username and password.",
                "error"
            )

            return render_template(
                "login.html"
            )

        conn = get_db()

        user = conn.execute(
            """
            SELECT *
            FROM users
            WHERE username = ?
            AND password = ?
            """,
            (
                username,
                password
            )
        ).fetchone()

        conn.close()

        if user:

            session["user_id"] = user["id"]
            session["username"] = user["username"]
            session["role"] = user["role"]
            session["full_name"] = user["full_name"]

            return redirect(
                url_for("dashboard")
            )

        flash(
            "Invalid username or password.",
            "error"
        )

    return render_template(
        "login.html"
    )


# ============================================================
# 🚪 LOGOUT
# ============================================================

@app.route("/logout")
def logout():

    session.clear()

    return redirect(
        url_for("home")
    )


# ============================================================
# 📊 DASHBOARD ROUTER
# ============================================================

@app.route("/dashboard")
@login_required
def dashboard():

    role = session.get("role")

    if role == "admin":

        return redirect(
            url_for("admin_dashboard")
        )

    if role == "teacher":

        return redirect(
            url_for("teacher_dashboard")
        )

    if role == "student":

        return redirect(
            url_for("student_dashboard")
        )

    session.clear()

    return redirect(
        url_for("login")
    )


# ============================================================
# 🛠️ ADMIN DASHBOARD
# ============================================================

@app.route("/admin/dashboard")
@role_required("admin")
def admin_dashboard():

    conn = get_db()

    students = conn.execute(
        """
        SELECT
            s.*,
            u.full_name,
            u.email,
            u.username

        FROM students s

        LEFT JOIN users u
        ON s.user_id = u.id

        ORDER BY s.id DESC
        """
    ).fetchall()

    user_count = conn.execute(
        """
        SELECT COUNT(*) AS count
        FROM users
        """
    ).fetchone()["count"]

    student_count = conn.execute(
        """
        SELECT COUNT(*) AS count
        FROM users
        WHERE role = 'student'
        """
    ).fetchone()["count"]

    teacher_count = conn.execute(
        """
        SELECT COUNT(*) AS count
        FROM users
        WHERE role = 'teacher'
        """
    ).fetchone()["count"]

    avg_marks = conn.execute(
        """
        SELECT COALESCE(
            AVG(marks),
            0
        ) AS average
        FROM students
        """
    ).fetchone()["average"]

    avg_attendance = conn.execute(
        """
        SELECT COALESCE(
            AVG(attendance),
            0
        ) AS average
        FROM students
        """
    ).fetchone()["average"]

    conn.close()

    return render_template(
        "admin_dashboard.html",

        students=students,

        user_count=user_count,

        student_count=student_count,

        teacher_count=teacher_count,

        avg_marks=round(
            avg_marks,
            1
        ),

        avg_attendance=round(
            avg_attendance,
            1
        ),

        username=session.get("username"),

        full_name=session.get("full_name")
    )


# ============================================================
# 👨‍🏫 TEACHER DASHBOARD
# ============================================================

@app.route("/teacher/dashboard")
@role_required("teacher")
def teacher_dashboard():

    conn = get_db()

    students = conn.execute(
        """
        SELECT
            s.*,
            u.full_name,
            u.email,
            u.username

        FROM students s

        LEFT JOIN users u
        ON s.user_id = u.id

        ORDER BY s.marks DESC
        """
    ).fetchall()

    avg_marks = conn.execute(
        """
        SELECT COALESCE(
            AVG(marks),
            0
        ) AS value

        FROM students
        """
    ).fetchone()["value"]

    avg_attendance = conn.execute(
        """
        SELECT COALESCE(
            AVG(attendance),
            0
        ) AS value

        FROM students
        """
    ).fetchone()["value"]

    total_students = conn.execute(
        """
        SELECT COUNT(*) AS value
        FROM students
        """
    ).fetchone()["value"]

    conn.close()

    return render_template(
        "teacher_dashboard.html",

        students=students,

        avg_marks=round(
            avg_marks,
            1
        ),

        avg_attendance=round(
            avg_attendance,
            1
        ),

        total_students=total_students,

        username=session.get("username"),

        full_name=session.get("full_name")
    )


# ============================================================
# 👨‍🎓 STUDENT DASHBOARD
# ============================================================

@app.route("/student/dashboard")
@role_required("student")
def student_dashboard():

    conn = get_db()

    student = conn.execute(
        """
        SELECT
            s.*,
            u.full_name,
            u.email,
            u.username

        FROM students s

        JOIN users u
        ON s.user_id = u.id

        WHERE s.user_id = ?
        """,
        (
            session["user_id"],
        )
    ).fetchone()

    announcements = conn.execute(
        """
        SELECT *
        FROM announcements

        ORDER BY id DESC

        LIMIT 5
        """
    ).fetchall()

    conn.close()

    if not student:

        flash(
            "Student profile not found.",
            "error"
        )

        return redirect(
            url_for("logout")
        )

    risk = calculate_risk(

        float(
            student["marks"]
        ),

        float(
            student["attendance"]
        ),

        int(
            student["assignments"]
        ),

        int(
            student["total_assignments"]
        )
    )

    return render_template(
        "student_dashboard.html",

        student=student,

        announcements=announcements,

        risk=risk,

        username=session.get("username"),

        full_name=session.get("full_name")
    )


# ============================================================
# 🤖 AI ACADEMIC INTELLIGENCE
# ============================================================

def calculate_risk(
    marks,
    attendance,
    assignments,
    total_assignments
):

    if total_assignments > 0:

        assignment_rate = (
            assignments /
            total_assignments
        ) * 100

    else:

        assignment_rate = 0

    # AI-style weighted academic score

    score = (

        marks * 0.45

        +

        attendance * 0.35

        +

        assignment_rate * 0.20

    )

    # ---------------------------------
    # LOW RISK
    # ---------------------------------

    if score >= 80:

        level = "Low Risk"

        label = "Excellent"

        recommendation = (
            "Excellent academic performance. "
            "Maintain your current study routine "
            "and explore advanced learning topics."
        )

    # ---------------------------------
    # MODERATE RISK
    # ---------------------------------

    elif score >= 65:

        level = "Moderate Risk"

        label = "Needs Attention"

        recommendation = (
            "Your performance needs some attention. "
            "Improve weak subjects, maintain attendance "
            "above 85%, and complete all assignments."
        )

    # ---------------------------------
    # HIGH RISK
    # ---------------------------------

    else:

        level = "High Risk"

        label = "Immediate Support"

        recommendation = (
            "Academic support is recommended. "
            "Meet your teacher or mentor, improve "
            "attendance, complete pending assignments "
            "and follow a focused weekly study plan."
        )

    return {

        "score": round(
            score,
            1
        ),

        "level": level,

        "label": label,

        "recommendation": recommendation,

        "marks": round(
            marks,
            1
        ),

        "attendance": round(
            attendance,
            1
        ),

        "assignment_rate": round(
            assignment_rate,
            1
        )
    }


@app.route("/ai")
@login_required
def ai_dashboard():

    conn = get_db()

    role = session.get("role")

    # Student sees only own analysis

    if role == "student":

        rows = conn.execute(
            """
            SELECT
                s.*,
                u.full_name

            FROM students s

            JOIN users u
            ON s.user_id = u.id

            WHERE s.user_id = ?
            """,
            (
                session["user_id"],
            )
        ).fetchall()

    # Teacher/Admin see all students

    else:

        rows = conn.execute(
            """
            SELECT
                s.*,
                u.full_name

            FROM students s

            JOIN users u
            ON s.user_id = u.id

            ORDER BY s.marks ASC
            """
        ).fetchall()

    conn.close()

    analyses = []

    for row in rows:

        result = calculate_risk(

            float(
                row["marks"]
            ),

            float(
                row["attendance"]
            ),

            int(
                row["assignments"]
            ),

            int(
                row["total_assignments"]
            )
        )

        analyses.append({

            "name": row["full_name"],

            "course": row["course"],

            **result

        })

    return render_template(
        "ai_dashboard.html",

        analyses=analyses,

        username=session.get("username"),

        full_name=session.get("full_name"),

        role=session.get("role")
    )


# ============================================================
# 🤖 AI API
# ============================================================

@app.route(
    "/api/ai/analyze",
    methods=["POST"]
)
@login_required
def api_ai_analyze():

    data = request.get_json(
        silent=True
    ) or {}

    try:

        marks = float(
            data.get(
                "marks",
                0
            )
        )

        attendance = float(
            data.get(
                "attendance",
                0
            )
        )

        assignments = int(
            data.get(
                "assignments",
                0
            )
        )

        total_assignments = int(
            data.get(
                "total_assignments",
                10
            )
        )

    except (
        TypeError,
        ValueError
    ):

        return jsonify({
            "error":
            "Invalid academic values."
        }), 400

    result = calculate_risk(

        marks,

        attendance,

        assignments,

        total_assignments
    )

    return jsonify(result)


# ============================================================
# 🌐 PUBLIC COURSES
# ============================================================

@app.route("/courses")
def courses():

    return render_template(
        "courses.html"
    )


# ============================================================
# 🎓 PUBLIC ACADEMICS
# ============================================================

@app.route("/academics")
def academics():

    return render_template(
        "academics.html"
    )


# ============================================================
# 📝 PUBLIC EXAMINATIONS
# ============================================================

@app.route("/examinations")
def examinations():

    return render_template(
        "examinations.html"
    )


# Keep /exams working also

@app.route("/exams")
def exams():

    return redirect(
        url_for("examinations")
    )


# ============================================================
# 📋 PUBLIC ASSIGNMENTS
# ============================================================

@app.route("/assignments")
def assignments():

    return render_template(
        "assignments.html"
    )


# ============================================================
# 📢 PUBLIC ANNOUNCEMENTS
# ============================================================

@app.route("/announcements")
def announcements():

    conn = get_db()

    announcement_list = conn.execute(
        """
        SELECT *
        FROM announcements

        ORDER BY id DESC
        """
    ).fetchall()

    conn.close()

    return render_template(
        "announcements.html",

        announcements=announcement_list
    )


# ============================================================
# 📞 PUBLIC CONTACT
# ============================================================

@app.route("/contact")
def contact():

    return render_template(
        "contact.html"
    )


# ============================================================
# 📊 ATTENDANCE
# ============================================================

@app.route("/attendance")
@login_required
def attendance():

    return render_template(
        "info_page.html",
        page="attendance"
    )


# ============================================================
# ERROR HANDLERS
# ============================================================

@app.errorhandler(404)
def page_not_found(error):

    return render_template(
        "home.html"
    ), 404


# ============================================================
# RUN APPLICATION
# ============================================================

if __name__ == "__main__":

    init_db()

    print()
    print("=" * 60)
    print("🤖 EDUAI EDUCATION MANAGEMENT PORTAL")
    print("=" * 60)
    print()
    print("🌐 Public Home:")
    print("   http://127.0.0.1:5000/")
    print()
    print("🔐 Login:")
    print("   http://127.0.0.1:5000/login")
    print()
    print("📚 Courses:")
    print("   http://127.0.0.1:5000/courses")
    print()
    print("🎓 Academics:")
    print("   http://127.0.0.1:5000/academics")
    print()
    print("📝 Examinations:")
    print("   http://127.0.0.1:5000/examinations")
    print()
    print("🤖 AI:")
    print("   http://127.0.0.1:5000/ai")
    print()
    print("=" * 60)

    app.run(
        debug=True,
        host="127.0.0.1",
        port=5000
    )