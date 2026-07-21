import sqlite3
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)
DB_NAME = "student.db"

def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def create_table():
    conn = get_db()
    conn.execute("""
    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        age INTEGER,
        gender TEXT,
        course TEXT,
        phone TEXT,
        email TEXT,
        address TEXT
    )
    """)
    conn.commit()
    conn.close()

create_table()

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/add", methods=["GET", "POST"])
def add_student():
    if request.method == "POST":
        conn = get_db()
        conn.execute(
            "INSERT INTO students (name, age, gender, course, phone, email, address) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (
                request.form["name"],
                request.form["age"],
                request.form["gender"],
                request.form["course"],
                request.form["phone"],
                request.form["email"],
                request.form["address"],
            ),
        )
        conn.commit()
        conn.close()
        return redirect(url_for("students"))
    return render_template("add_students.html")

@app.route("/students")
def students():
    conn = get_db()
    student_list = conn.execute("SELECT * FROM students ORDER BY id DESC").fetchall()
    conn.close()
    return render_template("students.html", students=student_list)

@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_student(id):
    conn = get_db()
    if request.method == "POST":
        conn.execute(
            "UPDATE students SET name=?, age=?, gender=?, course=?, phone=?, email=?, address=? "
            "WHERE id=?",
            (
                request.form["name"],
                request.form["age"],
                request.form["gender"],
                request.form["course"],
                request.form["phone"],
                request.form["email"],
                request.form["address"],
                id,
            ),
        )
        conn.commit()
        conn.close()
        return redirect(url_for("students"))

    student = conn.execute("SELECT * FROM students WHERE id=?", (id,)).fetchone()
    conn.close()
    return render_template("edit_students.html", student=student)

@app.route("/delete/<int:id>")
def delete_student(id):
    conn = get_db()
    conn.execute("DELETE FROM students WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect(url_for("students"))

@app.route("/search", methods=["GET", "POST"])
def search():
    students = []
    if request.method == "POST":
        keyword = request.form.get("keyword", "")
        conn = get_db()
        students = conn.execute(
            "SELECT * FROM students WHERE name LIKE ? OR course LIKE ?",
            ("%" + keyword + "%", "%" + keyword + "%"),
        ).fetchall()
        conn.close()
    return render_template("search.html", students=students)

if __name__ == "__main__":
    app.run(debug=True)