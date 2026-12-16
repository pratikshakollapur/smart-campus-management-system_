
import random
from datetime import date, timedelta

from database import connect_db


random.seed(42)

# 50 realistic fictional student names
names = [
    "Aarav Sharma", "Ananya Patel", "Rohan Mehta",
    "Sneha Kulkarni", "Aditya Deshmukh", "Priya Nair",
    "Rahul Verma", "Kavya Reddy", "Arjun Singh",
    "Ishita Joshi", "Karan Malhotra", "Meera Iyer",
    "Siddharth Rao", "Pooja Shah", "Vikram Patil",
    "Aditi Mishra", "Nikhil Gupta", "Riya Kapoor",
    "Varun Shetty", "Neha Chavan", "Sahil Khan",
    "Tanvi More", "Akash Pawar", "Diya Menon",
    "Manish Yadav", "Shreya Desai", "Harsh Agarwal",
    "Simran Kaur", "Omkar Jadhav", "Nandini Bose",
    "Abhishek Tiwari", "Maya Fernandes", "Pranav Kulkarni",
    "Sakshi Thakur", "Yash Sinha", "Anjali Naik",
    "Dev Malhotra", "Aishwarya Pillai", "Ritesh Sawant",
    "Ira Chatterjee", "Saurabh More", "Kriti Bansal",
    "Atharva Joshi", "Mitali Ghosh", "Dhruv Shah",
    "Komal Patil", "Shivam Das", "Avani Rao",
    "Parth Mehta", "Lavanya Krishnan"
]

subjects = [
    "Python Programming",
    "Database Management Systems",
    "Data Structures and Algorithms",
    "Software Engineering"
]

exams = [
    ("Internal Assessment", 90),
    ("Midterm Examination", 60),
    ("End Semester Examination", 30)
]

departments = [
    "Computer Applications",
    "Computer Science",
    "Information Technology"
]


def generate_student_data():

    conn = connect_db()
    cursor = conn.cursor()

    try:
        # Prevent accidental duplicate generation
        cursor.execute("SELECT COUNT(*) FROM students")
        existing_students = cursor.fetchone()[0]

        if existing_students > 0:
            print("Student records already exist.")
            print("No new records were inserted.")
            return

        # Balanced categories for meaningful risk analysis
        profiles = (
            ["Low"] * 17 +
            ["Medium"] * 17 +
            ["High"] * 16
        )

        random.shuffle(profiles)

        today = date.today()

        for i, name in enumerate(names):

            profile = profiles[i]

            # Generate academic and attendance patterns
            if profile == "Low":
                target_marks = random.randint(84, 95)
                present_days = random.randint(27, 30)

            elif profile == "Medium":
                target_marks = random.randint(65, 76)
                present_days = random.randint(21, 25)

            else:
                # Half have weak academic performance
                # Half have poor attendance
                if i % 2 == 0:
                    target_marks = random.randint(43, 56)
                    present_days = random.randint(21, 26)
                else:
                    target_marks = random.randint(65, 76)
                    present_days = random.randint(12, 17)

            # Insert student
            email = f"student{i + 1:03d}@example.invalid"
            department = random.choice(departments)
            semester = random.randint(1, 6)

            cursor.execute("""
                INSERT INTO students
                (name, email, department, semester)
                VALUES (?, ?, ?, ?)
            """, (name, email, department, semester))

            student_id = cursor.lastrowid

            # Generate attendance for 30 days
            attendance_statuses = (
                ["Present"] * present_days
            )

            late_days = min(
                random.randint(0, 2),
                present_days
            )

            for j in range(late_days):
                attendance_statuses[j] = "Late"

            attendance_statuses += (
                ["Absent"] * (30 - present_days)
            )

            random.shuffle(attendance_statuses)

            for day_number, status in enumerate(attendance_statuses):

                attendance_date = (
                    today - timedelta(days=29 - day_number)
                ).isoformat()

                cursor.execute("""
                    INSERT INTO attendance
                    (student_id, attendance_date, status)
                    VALUES (?, ?, ?)
                """, (student_id, attendance_date, status))

            # Generate 4 subjects x 3 exams
            for subject in subjects:

                for exam_name, days_ago in exams:

                    marks = round(
                        target_marks + random.uniform(-3, 3),
                        2
                    )

                    marks = max(0, min(100, marks))

                    exam_date = (
                        today - timedelta(days=days_ago)
                    ).isoformat()

                    cursor.execute("""
                        INSERT INTO academic_records
                        (
                            student_id,
                            subject,
                            exam_name,
                            total_marks,
                            marks_obtained,
                            exam_date
                        )
                        VALUES (?, ?, ?, ?, ?, ?)
                    """, (
                        student_id,
                        subject,
                        exam_name,
                        100,
                        marks,
                        exam_date
                    ))

        conn.commit()

        print("\nStudent dataset generated successfully!")
        print("----------------------------------------")
        print("Students: 50")
        print("Attendance records: 1500")
        print("Academic records: 600")
        print("----------------------------------------")

    except Exception as e:
        conn.rollback()
        print("Error generating dataset:", e)

    finally:
        conn.close()


if __name__ == "__main__":
    generate_student_data()
