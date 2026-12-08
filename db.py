import mariadb
import sys

def get_connection():
    try:
        conn = mariadb.connect(
            user="portal_user",
            password="portal123",
            host="localhost",
            port=3306,
            database="filetrack_db"
        )
        return conn
    except mariadb.Error as e:
        print(f"Error connecting to MariaDB: {e}")
        sys.exit(1)

if __name__ == "__main__":
    conn = get_connection()
    print("✅ Connected to MariaDB successfully")
    conn.close()

def add_file_movement(file_id, from_dept, to_dept, remarks):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO file_movements (file_id, from_department, to_department, remarks)
        VALUES (%s, %s, %s, %s)
    """, (file_id, from_dept, to_dept, remarks))

    conn.commit()
    conn.close()

def update_file_status(file_id, status):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        UPDATE files
        SET current_status = %s
        WHERE file_id = %s
    """, (status, file_id))

    conn.commit()
    conn.close()

def get_file_movements(file_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT from_department, to_department, moved_on, remarks
        FROM movements
        WHERE file_id = %s
        ORDER BY moved_on DESC
    """, (file_id,))

    movements = cursor.fetchall()

    cursor.close()
    conn.close()

    return movements