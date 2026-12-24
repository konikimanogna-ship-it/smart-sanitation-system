
import sqlite3

DATABASE_NAME = "database.db"
def init_db():
    create_tables()

# Connect to Database
def get_db_connection():
    conn = sqlite3.connect(DATABASE_NAME)
    conn.row_factory = sqlite3.Row
    return conn


# Create Database Tables
def create_tables():

    conn = get_db_connection()
    cursor = conn.cursor()

    # Users Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        role TEXT DEFAULT 'student'
    )
    """)

    # Staff Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS staff (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL
    )
    """)

    # Complaints Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS complaints (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        category TEXT NOT NULL,
        location TEXT NOT NULL,
        description TEXT NOT NULL,
        image_filename TEXT,
        status TEXT DEFAULT 'Pending',
        admin_remark TEXT,
        staff_remark TEXT,
        assigned_staff_id INTEGER,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id),
        FOREIGN KEY(assigned_staff_id) REFERENCES staff(id)
    )
    """)

    # Feedback Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS feedback (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        rating INTEGER NOT NULL,
        message TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)

    conn.commit()
    conn.close()


# Insert Feedback
def add_feedback(user_id, rating, message):

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO feedback (user_id, rating, message)
    VALUES (?, ?, ?)
    """, (user_id, rating, message))

    conn.commit()
    conn.close()


# Get All Complaints
def get_all_complaints():

    conn = get_db_connection()

    complaints = conn.execute("""
    SELECT complaints.*, users.name AS student_name
    FROM complaints
    JOIN users ON complaints.user_id = users.id
    ORDER BY complaints.created_at DESC
    """).fetchall()

    conn.close()

    return complaints


# Get Student Complaints
def get_student_complaints(user_id):

    conn = get_db_connection()

    complaints = conn.execute("""
    SELECT * FROM complaints
    WHERE user_id = ?
    ORDER BY created_at DESC
    """, (user_id,)).fetchall()

    conn.close()

    return complaints


# Update Complaint Status
def update_complaint_status(complaint_id, status, remark):

    conn = get_db_connection()

    conn.execute("""
    UPDATE complaints
    SET status = ?, admin_remark = ?
    WHERE id = ?
    """, (status, remark, complaint_id))

    conn.commit()
    conn.close()


# Assign Staff
def assign_staff(complaint_id, staff_id):

    conn = get_db_connection()

    conn.execute("""
    UPDATE complaints
    SET assigned_staff_id = ?
    WHERE id = ?
    """, (staff_id, complaint_id))

    conn.commit()
    conn.close()


# Get Dashboard Counts
def get_complaint_counts():

    conn = get_db_connection()

    total = conn.execute(
        "SELECT COUNT(*) FROM complaints"
    ).fetchone()[0]

    pending = conn.execute(
        "SELECT COUNT(*) FROM complaints WHERE status='Pending'"
    ).fetchone()[0]

    progress = conn.execute(
        "SELECT COUNT(*) FROM complaints WHERE status='In Progress'"
    ).fetchone()[0]

    resolved = conn.execute(
        "SELECT COUNT(*) FROM complaints WHERE status='Resolved'"
    ).fetchone()[0]

    conn.close()

    return total, pending, progress, resolved


# Initialize Database
if __name__ == "__main__":
    create_tables()
    print("Database and tables created successfully!")
int_db = create_tables
get_db =get_db_connection