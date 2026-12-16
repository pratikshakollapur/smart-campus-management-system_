
from database import connect_db

def reset_student_data():

    conn = connect_db()
    cursor = conn.cursor()

    try:
        # Delete dependent records first
        cursor.execute("DELETE FROM attendance")
        cursor.execute("DELETE FROM academic_records")
        cursor.execute("DELETE FROM complaints")
        cursor.execute("DELETE FROM service_requests")

        # Delete student login accounts
        cursor.execute("DELETE FROM users WHERE role = 'student'")

        # Delete student records
        cursor.execute("DELETE FROM students")

        conn.commit()

        print("All existing student data deleted successfully!")
        print("Admin account and database tables preserved.")

    except Exception as e:
        conn.rollback()
        print("Error:", e)

    finally:
        conn.close()


if __name__ == "__main__":
    confirm = input("Are you sure you want to delete all student data? (yes/no): ")

    if confirm.lower() == "yes":
        reset_student_data()
    else:
        print("Operation cancelled.")
