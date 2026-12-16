
from getpass import getpass
from database import connect_db
from modules.auth import hash_password


def reset_admin_password():

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT user_id, email
        FROM users
        WHERE role = 'admin'
    """)

    admins = cursor.fetchall()

    if not admins:
        print("No admin account found.")
        conn.close()
        return

    print("\nExisting Admin Accounts:")

    for i, admin in enumerate(admins, start=1):
        print(f"{i}. {admin[1]}")

    if len(admins) == 1:
        selected_admin = admins[0]
    else:
        try:
            choice = int(input("\nSelect Admin account number: "))
            selected_admin = admins[choice - 1]

        except (ValueError, IndexError):
            print("Invalid selection.")
            conn.close()
            return

    print(f"\nResetting password for: {selected_admin[1]}")

    password = getpass("Enter New Password: ")
    confirm = getpass("Confirm New Password: ")

    if len(password) < 8:
        print("Password must contain at least 8 characters.")
        conn.close()
        return

    if password != confirm:
        print("Passwords do not match.")
        conn.close()
        return

    password_hash = hash_password(password)

    cursor.execute("""
        UPDATE users
        SET password_hash = ?
        WHERE user_id = ? AND role = 'admin'
    """, (password_hash, selected_admin[0]))

    conn.commit()
    conn.close()

    print("\nAdmin password reset successfully!")


if __name__ == "__main__":
    reset_admin_password()
