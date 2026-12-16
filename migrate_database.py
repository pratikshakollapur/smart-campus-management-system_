
import sqlite3
import shutil
import os

# Database location
db_path = "campus.db"
backup_path = "campus_backup.db"

# Create database backup
if not os.path.exists(backup_path):
    shutil.copy2(db_path, backup_path)

print("Database backup created successfully!")

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Temporarily disable foreign key checking
cursor.execute("PRAGMA foreign_keys = OFF")

try:

    conn.execute("BEGIN")

    # Create new attendance table
    cursor.execute("""
        CREATE TABLE attendance_new (
            attendance_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            attendance_date TEXT NOT NULL,
            status TEXT NOT NULL
                CHECK(status IN ('Present', 'Absent', 'Late')),

            FOREIGN KEY (student_id)
                REFERENCES students(student_id)
                ON DELETE CASCADE,

            UNIQUE(student_id, attendance_date)
        )
    """)

    # Copy existing attendance records
    cursor.execute("""
        INSERT INTO attendance_new
        SELECT * FROM attendance
    """)

    # Create new academic records table
    cursor.execute("""
        CREATE TABLE academic_records_new (
            academic_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            subject TEXT NOT NULL,
            exam_name TEXT NOT NULL,
            total_marks REAL NOT NULL,
            marks_obtained REAL NOT NULL,
            exam_date TEXT,

            FOREIGN KEY (student_id)
                REFERENCES students(student_id)
                ON DELETE CASCADE,

            CHECK(total_marks > 0),
            CHECK(marks_obtained >= 0 AND
                  marks_obtained <= total_marks),

            UNIQUE(student_id, subject, exam_name)
        )
    """)

    # Copy existing academic records
    cursor.execute("""
        INSERT INTO academic_records_new
        SELECT * FROM academic_records
    """)

    # Replace old tables
    cursor.execute("DROP TABLE attendance")
    cursor.execute("DROP TABLE academic_records")

    cursor.execute("""
        ALTER TABLE attendance_new
        RENAME TO attendance
    """)

    cursor.execute("""
        ALTER TABLE academic_records_new
        RENAME TO academic_records
    """)

    conn.commit()

    print("Database migration completed successfully!")

except Exception as e:

    conn.rollback()
    print("Migration failed:", e)

finally:

    cursor.execute("PRAGMA foreign_keys = ON")
    conn.close()
