from flask import Flask, render_template, request, redirect, url_for
from db import get_connection

app = Flask(__name__)

# ---------------- HOME ----------------
@app.route("/")
def home():
    return redirect(url_for("files_page"))

# ---------------- FILE LIST ----------------
@app.route("/files")
def files_page():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT file_id, file_number, subject, current_status
        FROM files
        ORDER BY file_id DESC
    """)
    files = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("files.html", files=files)


# ---------------- ADD FILE ----------------
@app.route("/add-file", methods=["GET", "POST"])
def add_file():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == "POST":
        file_number = request.form.get("file_number")
        subject = request.form.get("subject")

        if not file_number or not subject:
            cursor.close()
            conn.close()
            return "File Number and Subject are required ❌"

        cursor.execute("""
            INSERT INTO files (file_number, subject, current_status)
            VALUES (%s, %s, 'OPEN')
        """, (file_number, subject))

        conn.commit()
        cursor.close()
        conn.close()

        return redirect(url_for("files_page"))

    cursor.close()
    conn.close()
    return render_template("add_file.html")


# ---------------- MOVE FILE ----------------
@app.route("/move-file", methods=["GET", "POST"])
def move_file():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    # ---------- POST ----------
    if request.method == "POST":
        file_id = request.form.get("file_id")
        from_dept = request.form.get("from_department")
        to_dept = request.form.get("to_department")
        remarks = request.form.get("remarks")

        if not file_id:
            cursor.close()
            conn.close()
            return "Please select a file ❌"

        # Check file status
        cursor.execute(
            "SELECT current_status FROM files WHERE file_id = %s",
            (file_id,)
        )
        result = cursor.fetchone()

        if not result:
            cursor.close()
            conn.close()
            return "File not found ❌"

        if result["current_status"] == "CLOSED":
            cursor.close()
            conn.close()
            return "This file is CLOSED and cannot be moved ❌"

        # Insert movement
        cursor.execute("""
            INSERT INTO file_movements
            (file_id, from_department, to_department, remarks)
            VALUES (%s, %s, %s, %s)
        """, (file_id, from_dept, to_dept, remarks))

        # Update status
        cursor.execute("""
            UPDATE files
            SET current_status = 'INTRANSIT'
            WHERE file_id = %s
        """, (file_id,))

        conn.commit()
        cursor.close()
        conn.close()

        return redirect(url_for("files_page"))

    # ---------- GET ----------
    cursor.execute("""
        SELECT file_id, file_number, subject
        FROM files
        WHERE current_status != 'CLOSED'
        ORDER BY file_id DESC
    """)
    files = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("move_file.html", files=files)


# ---------------- FILE HISTORY ----------------
@app.route("/file-history/<int:file_id>")
def file_history(file_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT 
            f.file_number,
            f.subject,
            m.from_department,
            m.to_department,
            m.remarks,
            m.moved_on
        FROM file_movements m
        JOIN files f ON f.file_id = m.file_id
        WHERE f.file_id = %s
        ORDER BY m.moved_on DESC
    """, (file_id,))

    history = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("file_history.html", history=history)


# ---------------- CLOSE FILE ----------------
@app.route("/close-file/<int:file_id>")
def close_file(file_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE files
        SET current_status = 'CLOSED'
        WHERE file_id = %s
    """, (file_id,))

    conn.commit()
    cursor.close()
    conn.close()

    return redirect(url_for("files_page"))


# ---------------- TEST DB ----------------
@app.route("/test-db")
def test_db():
    conn = get_connection()
    conn.close()
    return "Database connection from Flask successful ✅"


# ---------------- RUN APP ----------------
if __name__ == "__main__":
    app.run(debug=True)