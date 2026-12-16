
import re
from getpass import getpass

from database import connect_db
from modules.auth import hash_password


def create_admin():

    print("\n===== Create Admin Account =====")

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT COUNT(*) FROM users WHERE role = 'admin'"
    )

    if cursor.fetchone()[0] > 0:
        print("An admin account already exists.")
        conn.close()
        return

    email = input("Enter Admin Email: ").strip().lower()

    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
        print("Please enter a valid email.")
        conn.close()
        return

    password = getpass("Create Admin Password: ")
    confirm_password = getpass("Confirm Admin Password: ")

    if len(password) < 8:
        print("Password must contain at least 8 characters.")
        conn.close()
        return

    if password != confirm_password:
        print("Passwords do not match.")
        conn.close()
        return

    try:
        password_hash = hash_password(password)

        cursor.execute("""
            INSERT INTO users
            (email, password_hash, role, student_id)
            VALUES (?, ?, 'admin', NULL)
        """, (email, password_hash))

        conn.commit()

        print("\nAdmin account created successfully!")

    except Exception as e:
        print(f"Unable to create admin: {e}")

    finally:
        conn.close()


if __name__ == "__main__":
    create_admin()
