from database import connect_db

conn = connect_db()
cursor = conn.cursor()

cursor.execute("""
    UPDATE students
    SET email = REPLACE(email, '@example.invalid', '@moderncoe.in')
    WHERE email LIKE '%@example.invalid'
""")

conn.commit()

print("Student email addresses updated:", cursor.rowcount)

conn.close()