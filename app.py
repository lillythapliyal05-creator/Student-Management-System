
from flask import Flask, render_template, request, redirect, flash
import sqlite3
from pathlib import Path
import os
import database

app = Flask(__name__)

app.secret_key = os.environ.get("SECRET_KEY")

DB_PATH = Path(__file__).with_name("students.db")


# HOME PAGE: ADD AND DISPLAY STUDENTS
@app.route("/", methods=["GET", "POST"])
def home():

    if request.method == "POST":

        name = request.form.get("student_name", "").strip()
        roll = request.form.get("roll_number", "").strip()
        email = request.form.get("email_address", "").strip()
        course = request.form.get("course_name", "").strip()

        # Check empty fields
        if not all([name, roll, email, course]):
            flash("Please fill all the fields.", "error")
            return redirect("/")

        with sqlite3.connect(DB_PATH, timeout=30) as conn:

            cursor = conn.cursor()

            # Check duplicate roll number
            cursor.execute(
                "SELECT id FROM students WHERE roll_number = ?",
                (roll,)
            )

            existing_student = cursor.fetchone()

            if existing_student:
                flash("This Roll Number is already registered!", "error")
                return redirect("/")

            # Insert new student
            cursor.execute("""
                INSERT INTO students
                (name, roll_number, email, course)
                VALUES (?, ?, ?, ?)
            """, (name, roll, email, course))

            conn.commit()

        flash("Student registered successfully!", "success")
        return redirect("/")

    with sqlite3.connect(DB_PATH, timeout=30) as conn:

        search = request.args.get("search", "").strip()

        cursor = conn.cursor()

        cursor.execute("""
            SELECT * FROM students
            WHERE name LIKE ? OR roll_number LIKE ?
        """, ('%' + search + '%', '%' + search + '%'))

        students = cursor.fetchall()

    return render_template("index.html", students=students)


# DASHBOARD
@app.route("/dashboard")
def dashboard():

    with sqlite3.connect(DB_PATH, timeout=30) as conn:

        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM students")
        total_students = cursor.fetchone()[0]

        cursor.execute(
            "SELECT COUNT(DISTINCT course) FROM students"
        )
        total_courses = cursor.fetchone()[0]

        cursor.execute("""
            SELECT course, COUNT(*)
            FROM students
            GROUP BY course
        """)

        course_stats = cursor.fetchall()

    return render_template(
        "dashboard.html",
        total_students=total_students,
        total_courses=total_courses,
        course_stats=course_stats
    )


# UPDATE STUDENT
@app.route("/update/<int:id>", methods=["GET", "POST"])
def update_student(id):

    with sqlite3.connect(DB_PATH, timeout=30) as conn:

        cursor = conn.cursor()

        if request.method == "POST":

            name = request.form.get("student_name", "").strip()
            roll = request.form.get("roll_number", "").strip()
            email = request.form.get("email_address", "").strip()
            course = request.form.get("course_name", "").strip()

            if not all([name, roll, email, course]):
                flash("Please fill all the fields.", "error")
                return redirect(f"/update/{id}")

            # Check duplicate roll number excluding current student
            cursor.execute("""
                SELECT id FROM students
                WHERE roll_number = ? AND id != ?
            """, (roll, id))

            existing_student = cursor.fetchone()

            if existing_student:
                flash("This Roll Number is already used by another student!", "error")
                return redirect(f"/update/{id}")

            cursor.execute("""
                UPDATE students
                SET name=?, roll_number=?, email=?, course=?
                WHERE id=?
            """, (name, roll, email, course, id))

            conn.commit()

            flash("Student details updated successfully!", "success")
            return redirect("/")

        cursor.execute(
            "SELECT * FROM students WHERE id=?", (id,)
        )

        student = cursor.fetchone()

    if student is None:
        return "Student not found", 404

    return render_template("update.html", student=student)


# DELETE STUDENT
@app.route("/delete/<int:id>")
def delete_student(id):

    with sqlite3.connect(DB_PATH, timeout=30) as conn:

        cursor = conn.cursor()

        cursor.execute(
            "DELETE FROM students WHERE id=?",
            (id,)
        )

        conn.commit()

    flash("Student deleted successfully!", "success")
    return redirect("/")

# ERROR HANDLING

@app.errorhandler(404)
def page_not_found(error):
    return render_template("404.html"), 404

@app.errorhandler(500)
def internal_server_error(error):
    return render_template("500.html"), 500

# RUN APPLICATION
if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)
    
    





