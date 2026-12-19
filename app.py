import os
from dotenv import load_dotenv
from flask import Flask, render_template, request,session,redirect
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash
load_dotenv()
app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY")
print("Secret key loaded:", bool(app.secret_key))
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = False

# DATABASE CONNECTION
def get_db_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        port=4000,
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME"),
        ssl_ca="isrgrootx1 (4).pem",
        ssl_verify_cert=True
    )
# HOME PAGE
@app.route("/")
def home():
    return render_template("index.html")


# STUDENT REGISTRATION
@app.route("/register", methods=["GET", "POST"])
def register():
    message = ""

    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        course = request.form["course"]
        semester = int(request.form["semester"])
        password = request.form["password"]

        password_hash = generate_password_hash(password)

        db = get_db_connection()
        cursor = db.cursor()

        try:
            sql = """
            INSERT INTO students
            (name, email, course, semester, password_hash)
            VALUES (%s, %s, %s, %s, %s)
            """

            values = (
                name, email, course,
                semester, password_hash
            )

            cursor.execute(sql, values)
            db.commit()

            message = "Registration successful!"

        except mysql.connector.Error:
            db.rollback()
            message = "Registration failed. Check your details or email."

        finally:
            cursor.close()
            db.close()

    return render_template("register.html", message=message)


# STUDENT LOGIN
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "GET":
        return render_template("login.html", message="")

    email = request.form["email"]
    password = request.form["password"]

    db = get_db_connection()
    cursor = db.cursor()

    cursor.execute(
        "SELECT name, password_hash,email FROM students WHERE email = %s",
        (email,)
    )

    student = cursor.fetchone()

    cursor.close()
    db.close()

    if student and student[1] and check_password_hash(student[1], password):
        session["student_name"] = student[0]
        session["student_email"] = student[2]

        return render_template("dashboard.html", name=student[0],email=student[2])

    return render_template(
        "login.html",
        message="Invalid email or password!"
    )


@app.route("/dashboard")
def dashboard():
    if "student_name" not in session:
        return render_template("login.html", message="Please log in first.")

    return render_template(
        "dashboard.html",
        name=session["student_name"],
        email=session["student_email"]
    )

# COLLEGE NOTICES
@app.route("/notices")
def notices():
    if "student_name" not in session:
        return redirect("/login")

    db = get_db_connection()
    cursor = db.cursor()

    cursor.execute(
        "SELECT title, description, notice_date FROM notices"
    )

    notices = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template("notices.html", notices=notices)


# COLLEGE EVENTS
@app.route("/events")
def events():
    if "student_name" not in session:
        return redirect("/login")

    db = get_db_connection()
    cursor = db.cursor()

    cursor.execute(
        "SELECT event_name, description, event_date, venue FROM events"
    )
    events = cursor.fetchall()
    cursor.close()
    db.close()
    print("TEMPLATE FOLDER:", app.template_folder)
    print("APP LOCATION:", app.root_path)
    return render_template("events.html", events=events)
@app.route("/register_event", methods=["POST"])
def register_event():

    if "student_name" not in session:
        return redirect("/login")

    event_name = request.form.get("event_name")

    conn = get_db_connection()
    cursor = conn.cursor()

    # Check whether the event exists
    cursor.execute(
        "SELECT event_name FROM events WHERE event_name = %s",
        (event_name,)
    )

    if not cursor.fetchone():
        cursor.close()
        conn.close()
        return redirect("/events")

    # Prevent duplicate registrations
    cursor.execute(
        """SELECT registration_id FROM event_registrations
           WHERE student_name = %s AND event_name = %s""",
        (session["student_name"], event_name)
    )

    if cursor.fetchone():
        cursor.close()
        conn.close()
        return redirect("/events")

    # Save registration
    cursor.execute(
        """INSERT INTO event_registrations
           (student_name, event_name, email)
           VALUES (%s, %s, %s)""",
        (
            session["student_name"],
            event_name,
            session["student_email"]
        )
    )

    conn.commit()

    cursor.close()
    conn.close()

    return redirect("/events?registered=success")
@app.route("/my_events")
def my_events():

    if "student_name" not in session:
        return redirect("/login")

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        """SELECT event_name, registration_date
           FROM event_registrations
           WHERE student_name = %s""",
        (session["student_name"],)
    )

    events = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("my_events.html", events=events)
@app.route("/feedback", methods=["GET", "POST"])
def feedback():

    if "student_name" not in session:
        return redirect("/login")

    if request.method == "POST":

        feedback_text = request.form.get("feedback")

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            """INSERT INTO feedback
               (student_name, email, feedback)
               VALUES (%s, %s, %s)""",
            (
                session["student_name"],
                session["student_email"],
                feedback_text
            )
        )

        conn.commit()
        cursor.close()
        conn.close()

        return redirect("/feedback?submitted=success")

    return render_template("feedback.html")
@app.route("/complaint", methods=["GET", "POST"])
def complaint():

    if "student_name" not in session:
        return redirect("/login")

    if request.method == "POST":

        complaint_text = request.form.get("complaint")

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            """INSERT INTO complaints
               (student_name, email, complaint)
               VALUES (%s, %s, %s)""",
            (
                session["student_name"],
                session["student_email"],
                complaint_text
            )
        )

        conn.commit()
        cursor.close()
        conn.close()

        return redirect("/complaint?submitted=success")

    return render_template("complaint.html")
@app.route("/notifications")
def notifications():

    if "student_name" not in session:
        return redirect("/login")

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        """SELECT title, message, created_at
           FROM notifications
           ORDER BY created_at DESC"""
    )

    notifications = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template(
        "notifications.html",
        notifications=notifications
    )
@app.route("/admin/complaints")
def admin_complaints():

    if not session.get("admin_logged_in"):
        return redirect("/admin_login")

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        """SELECT student_name, email, complaint,
                  status, submitted_at,complaint_id
           FROM complaints
           ORDER BY submitted_at DESC"""
    )

    complaints = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template(
        "admin_complaints.html",
        complaints=complaints
    )
@app.route("/admin/add_notification", methods=["GET", "POST"])
def add_notification():

    if not session.get("admin_logged_in"):
        return redirect("/admin_login")

    if request.method == "POST":

        title = request.form.get("title", "").strip()
        message = request.form.get("message", "").strip()

        if not title or not message:
            return redirect("/admin/add_notification")

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            """INSERT INTO notifications (title, message)
               VALUES (%s, %s)""",
            (title, message)
        )

        conn.commit()
        cursor.close()
        conn.close()

        return redirect("/admin/add_notification?sent=success")

    return render_template("admin_add_notification.html")
@app.route("/admin/notifications")
def admin_notifications():

    if not session.get("admin_logged_in"):
        return redirect("/admin_login")

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        """SELECT notification_id, title, message, created_at
           FROM notifications
           ORDER BY created_at DESC"""
    )

    notifications = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template(
        "admin_notifications.html",
        notifications=notifications
    )
@app.route("/admin/delete_notification", methods=["POST"])
def delete_notification():

    if not session.get("admin_logged_in"):
        return redirect("/admin_login")

    notification_id = request.form.get("notification_id")

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM notifications WHERE notification_id = %s",
        (notification_id,)
    )

    conn.commit()
    cursor.close()
    conn.close()

    return redirect("/admin/notifications")
@app.route("/update_complaint_status", methods=["POST"])
def update_complaint_status():

    if not session.get("admin_logged_in"):
        return redirect("/admin_login")

    complaint_id = request.form.get("complaint_id")
    status = request.form.get("status")

    if status not in ["Pending", "In Progress", "Resolved"]:
        return redirect("/admin/complaints")

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        """UPDATE complaints
           SET status = %s
           WHERE complaint_id = %s""",
        (status, complaint_id)
    )

    conn.commit()
    cursor.close()
    conn.close()

    return redirect("/admin/complaints")
@app.route("/unregister_event", methods=["POST"])
def unregister_event():

    if "student_name" not in session:
        return redirect("/login")

    event_name = request.form.get("event_name")

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        """DELETE FROM event_registrations
           WHERE student_name = %s
           AND event_name = %s""",
        (session["student_name"], event_name)
    )

    conn.commit()

    cursor.close()
    conn.close()

    return redirect("/my_events")
@app.route("/admin/event_registrations")
def admin_event_registrations():

    if not session.get("admin_logged_in"):
        return redirect("/admin_login")

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        """SELECT student_name, event_name, email, registration_date
           FROM event_registrations
           ORDER BY registration_date DESC"""
    )

    registrations = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template(
        "admin_event_registrations.html",
        registrations=registrations
    )
@app.route("/admin/feedback")
def admin_feedback():

    if not session.get("admin_logged_in"):
        return redirect("/admin_login")

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        """SELECT student_name, email, feedback, submitted_at
           FROM feedback
           ORDER BY submitted_at DESC"""
    )

    feedbacks = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template(
        "admin_feedback.html",
        feedbacks=feedbacks
    )
# STUDY MATERIALS
@app.route("/notes")
def notes():
    if "student_name" not in session:
        return redirect("/login")

    db = get_db_connection()
    cursor = db.cursor()

    cursor.execute(
        "SELECT subject, topic, description, uploaded_by FROM notes"
    )

    notes = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template("notes.html", notes=notes)



# LOST AND FOUND
@app.route("/lost_found", methods=["GET", "POST"])
def lost_found():
    if "student_name" not in session:
        return redirect("/login")

    db = get_db_connection()
    cursor = db.cursor()
    if request.method == "POST":
        item_name = request.form["item_name"]
        description = request.form["description"]
        status = request.form["status"]
        contact_email = request.form["contact_email"]

        sql = """
        INSERT INTO lost_found
        (item_name, description, status, contact_email)
        VALUES (%s, %s, %s, %s)
        """

        values = (
            item_name,
            description,
            status,
            contact_email
        )

        cursor.execute(sql, values)
        db.commit()

    cursor.execute(
        "SELECT item_name, description, status, contact_email FROM lost_found"
    )

    items = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template("lost_found.html", items=items)

# MY PROFILE
@app.route("/profile")
def profile():
    if "student_email" not in session:
        return render_template("login.html", message="Please log in first.")

    email = session["student_email"]

    db = get_db_connection()
    cursor = db.cursor()

    cursor.execute(
        "SELECT name, email, course, semester FROM students WHERE email = %s",
        (email,)
    )

    student = cursor.fetchone()

    cursor.close()
    db.close()

    if student:
        return render_template("profile.html", student=student)

    return "Student not found."
# MY ATTENDANCE
@app.route("/attendance")
def attendance():
    if "student_name" not in session:
        return render_template("login.html", message="Please log in first.")

    student_name = session["student_name"]

    db = get_db_connection()
    cursor = db.cursor()

    cursor.execute(
        "SELECT subject, attendance_date, status FROM attendance WHERE student_name = %s",
        (student_name,)
    )

    records = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template("attendance.html", records=records)

# ADMIN LOGIN
@app.route("/admin_login", methods=["GET", "POST"])
def admin_login():
    if session.get("admin_logged_in"):
        return redirect("/admin_dashboard")

    message = ""
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if username == os.getenv("ADMIN_USERNAME") and check_password_hash(os.getenv("ADMIN_PASSWORD_HASH"), password):
            session["admin_logged_in"] = True
            return redirect("/admin_dashboard")

        else:
            message = "Invalid admin username or password!"

    return render_template(
        "admin_login.html",
        message=message
    )


# ADMIN DASHBOARD
@app.route("/admin_dashboard")
def admin_dashboard():
    if not session.get("admin_logged_in"):
        return redirect("/admin_login")

    return render_template("admin_dashboard.html")


# ADMIN LOGOUT
@app.route("/admin_logout")
def admin_logout():
    session.pop("admin_logged_in", None)
    return redirect("/")
# ADMIN ADD NOTICE
@app.route("/admin/notices", methods=["GET", "POST"])
def admin_notices():
    if not session.get("admin_logged_in"):
        return redirect("/admin_login")

    if request.method == "POST":
        title = request.form["title"]
        description = request.form["description"]
        notice_date = request.form["notice_date"]

        db = get_db_connection()
        cursor = db.cursor()

        cursor.execute(
            """
            INSERT INTO notices (title, description, notice_date)
            VALUES (%s, %s, %s)
            """,
            (title, description, notice_date)
        )

        db.commit()
        cursor.close()
        db.close()

        return render_template(
            "add_notice.html",
            message="Notice added successfully!"
        )

    return render_template("add_notice.html")
# ADMIN ADD EVENT
@app.route("/admin/events", methods=["GET", "POST"])
def admin_events():
    if not session.get("admin_logged_in"):
        return redirect("/admin_login")

    message = ""

    if request.method == "POST":
        event_name = request.form["event_name"]
        description = request.form["description"]
        event_date = request.form["event_date"]
        venue = request.form["venue"]

        db = get_db_connection()
        cursor = db.cursor()

        cursor.execute(
            """
            INSERT INTO events
            (event_name, description, event_date, venue)
            VALUES (%s, %s, %s, %s)
            """,
            (event_name, description, event_date, venue)
        )

        db.commit()
        cursor.close()
        db.close()

        message = "Event added successfully!"

    return render_template("add_event.html", message=message)
# ADMIN ADD STUDY MATERIALS
@app.route("/admin/notes", methods=["GET", "POST"])
def admin_notes():
    if not session.get("admin_logged_in"):
        return redirect("/admin_login")

    message = ""
    if request.method == "POST":
        subject = request.form["subject"]
        topic = request.form["topic"]
        description = request.form["description"]
        uploaded_by = request.form["uploaded_by"]

        db = get_db_connection()
        cursor = db.cursor()

        cursor.execute(
            """
            INSERT INTO notes
            (subject, topic, description, uploaded_by)
            VALUES (%s, %s, %s, %s)
            """,
            (subject, topic, description, uploaded_by)
        )

        db.commit()
        cursor.close()
        db.close()

        message = "Study material added successfully!"

    return render_template("add_notes.html", message=message)

# ADMIN VIEW STUDENTS
@app.route("/admin/students")
def admin_students():
    if not session.get("admin_logged_in"):
        return redirect("/admin_login")

    db = get_db_connection()
    cursor = db.cursor()

    cursor.execute("""
        SELECT student_id, name, email, course, semester
        FROM students
    """)

    students = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template(
        "view_students.html",
        students=students
    )
# ADMIN VIEW LOST AND FOUND
@app.route("/admin/lost_found")
def admin_lost_found():
    if not session.get("admin_logged_in"):
        return redirect("/admin_login")

    db = get_db_connection()
    cursor = db.cursor()

    cursor.execute("""
        SELECT item_name, description, status, contact_email
        FROM lost_found
    """)

    items = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template(
        "admin_lost_found.html",
        items=items
    )

# ADMIN MANAGE ATTENDANCE
@app.route("/admin/attendance", methods=["GET", "POST"])
def admin_attendance():
    if not session.get("admin_logged_in"):
        return redirect("/admin_login")

    message = ""

    db = get_db_connection()
    cursor = db.cursor()

    if request.method == "POST":
        student_name = request.form["student_name"]
        subject = request.form["subject"]
        attendance_date = request.form["attendance_date"]
        status = request.form["status"]

        cursor.execute(
            """
            INSERT INTO attendance
            (student_name, subject, attendance_date, status)
            VALUES (%s, %s, %s, %s)
            """,
            (student_name, subject, attendance_date, status)
        )

        db.commit()
        message = "Attendance added successfully!"

    cursor.execute("""
        SELECT student_name, subject, attendance_date, status
        FROM attendance
        ORDER BY attendance_date DESC
    """)

    records = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template(
        "admin_attendance.html",
        message=message,
        records=records
    )

# STUDENT LOGOUT
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

# RUN APPLICATION
if __name__ == "__main__":
    app.run(debug=False)

