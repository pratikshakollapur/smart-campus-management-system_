
import streamlit as st
from database import connect_db
import pandas as pd


def mark_attendance():
    st.subheader("Mark Student Attendance")

    conn = connect_db()

    try:
        students = pd.read_sql_query(
            "SELECT student_id, name FROM students ORDER BY student_id",
            conn
        )
    finally:
        conn.close()

    if students.empty:
        st.info("Please add students before marking attendance.")
        return

    student_options = {
        f"{row['student_id']} - {row['name']}": row['student_id']
        for _, row in students.iterrows()
    }

    selected_student = st.selectbox(
        "Select Student",
        list(student_options.keys())
    )

    student_id = student_options[selected_student]

    attendance_date = st.date_input("Attendance Date")

    status = st.selectbox(
        "Attendance Status",
        ["Present", "Absent", "Late"]
    )

    if st.button("Save Attendance"):
        conn = connect_db()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                INSERT INTO attendance
                (student_id, attendance_date, status)
                VALUES (%s, %s, %s)
            """, (student_id, str(attendance_date), status))

            conn.commit()
            st.success("Attendance marked successfully!")

        except Exception as e:
            conn.rollback()
            st.error(f"Unable to save attendance: {e}")

        finally:
            cursor.close()
            conn.close()


def view_attendance():
    st.subheader("Attendance Records")

    conn = connect_db()

    try:
        df = pd.read_sql_query("""
            SELECT
                attendance.attendance_id,
                students.student_id,
                students.name,
                attendance.attendance_date,
                attendance.status
            FROM attendance
            JOIN students
            ON attendance.student_id = students.student_id
            ORDER BY attendance.attendance_date DESC
        """, conn)
    finally:
        conn.close()

    if df.empty:
        st.info("No attendance records available.")
    else:
        st.success(f"Total Attendance Records: {len(df)}")

        st.dataframe(
            df,
            width="stretch",
            hide_index=True
        )


def attendance_summary():
    st.subheader("Student Attendance Summary")

    conn = connect_db()

    try:
        df = pd.read_sql_query("""
            SELECT
                students.student_id,
                students.name,
                COUNT(attendance.attendance_id) AS total_classes,

                SUM(
                    CASE
                        WHEN attendance.status IN ('Present', 'Late')
                        THEN 1 ELSE 0
                    END
                ) AS classes_attended,

                ROUND(
                    100.0 * SUM(
                        CASE
                            WHEN attendance.status IN ('Present', 'Late')
                            THEN 1 ELSE 0
                        END
                    ) / NULLIF(COUNT(attendance.attendance_id), 0),
                    2
                ) AS attendance_percentage

            FROM students

            LEFT JOIN attendance
            ON students.student_id = attendance.student_id

            GROUP BY students.student_id, students.name

            ORDER BY attendance_percentage ASC NULLS FIRST
        """, conn)
    finally:
        conn.close()

    if df.empty:
        st.info("No student records available.")
    else:
        df["attendance_percentage"] = (
            df["attendance_percentage"].fillna(0)
        )

        st.dataframe(
            df,
            width="stretch",
            hide_index=True
        )
