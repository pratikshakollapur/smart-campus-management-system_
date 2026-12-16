
import streamlit as st
import pandas as pd
from database import connect_db


def add_student():
    st.subheader("Add New Student")

    conn = connect_db()
    cursor = conn.cursor()

    try:
        cursor.execute(
            "SELECT COALESCE(MAX(student_id), 0) + 1 FROM students"
        )
        next_id = cursor.fetchone()[0]
    finally:
        cursor.close()
        conn.close()

    manual_id = st.checkbox("Enter Student ID manually")

    with st.form("student_form", clear_on_submit=True, enter_to_submit=False):

        if manual_id:
            student_id = st.number_input(
                "Student ID",
                min_value=1,
                value=next_id,
                step=1
            )
        else:
            st.text_input(
                "Student ID",
                value=f"Auto-generated: {next_id}",
                disabled=True
            )
            student_id = next_id

        name = st.text_input("Student Name")
        email = st.text_input("Email")
        department = st.text_input("Department / Stream")

        semester = st.number_input(
            "Semester",
            min_value=1,
            max_value=6,
            step=1
        )

        submitted = st.form_submit_button("Save Student")

    if submitted:

        if not name.strip():
            st.error("Please enter student name.")
            return

        conn = connect_db()
        cursor = conn.cursor()

        try:
            cursor.execute(
                """
                INSERT INTO students
                (student_id, name, email, department, semester)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (int(student_id), name, email, department, int(semester))
            )

            conn.commit()
            st.success("Student data saved successfully!")

        except Exception as e:
            conn.rollback()
            st.error(f"Unable to save student: {e}")

        finally:
            cursor.close()
            conn.close()


def view_students():

    st.subheader("View Student Details")

    conn = connect_db()

    try:
        df = pd.read_sql_query(
            "SELECT * FROM students ORDER BY student_id",
            conn
        )
    finally:
        conn.close()

    if df.empty:
        st.info("No student records available.")
        return

    search = st.text_input("🔍 Search Student by ID or Name")

    if search.strip():

        df = df[
            df["name"].astype(str).str.contains(
                search, case=False, na=False
            )
            |
            df["student_id"].astype(str).str.contains(
                search, na=False
            )
        ]

    if df.empty:
        st.warning("No matching student found.")
    else:
        st.dataframe(
            df,
            width="stretch",
            hide_index=True
        )

        st.success(f"Total matching students: {len(df)}")


def update_student():

    st.subheader("Edit Student Details")

    conn = connect_db()

    try:
        df = pd.read_sql_query(
            "SELECT * FROM students ORDER BY student_id",
            conn
        )
    finally:
        conn.close()

    if df.empty:
        st.info("No student records available.")
        return

    student_id = st.selectbox(
        "Select Student ID",
        df["student_id"].tolist(),
        key="update_student_id"
    )

    student = df[df["student_id"] == student_id].iloc[0]

    with st.form("update_student_form", clear_on_submit=True):

        st.write(f"Editing Student ID: {student_id}")

        name = st.text_input("Student Name", value=student["name"])
        email = st.text_input("Email", value=student["email"] or "")

        department = st.text_input(
            "Department",
            value=student["department"] or ""
        )

        semester = st.number_input(
            "Semester",
            min_value=1,
            max_value=6,
            value=int(student["semester"])
        )

        submitted = st.form_submit_button("Update Student")

    if submitted:

        if not name.strip():
            st.error("Student name cannot be empty.")
            return

        conn = connect_db()
        cursor = conn.cursor()

        try:
            cursor.execute(
                """
                UPDATE students
                SET name=%s, email=%s, department=%s, semester=%s
                WHERE student_id=%s
                """,
                (name, email, department, int(semester), int(student_id))
            )

            conn.commit()
            st.success("Student details updated successfully!")

        except Exception as e:
            conn.rollback()
            st.error(f"Unable to update student: {e}")

        finally:
            cursor.close()
            conn.close()


def delete_student():

    st.subheader("Delete Student Record")

    conn = connect_db()

    try:
        df = pd.read_sql_query(
            "SELECT student_id, name FROM students ORDER BY student_id",
            conn
        )
    finally:
        conn.close()

    if df.empty:
        st.info("No student records available.")
        return

    student_id = st.selectbox(
        "Select Student to Delete",
        df["student_id"].tolist(),
        key="delete_student_id"
    )

    student_name = df[
        df["student_id"] == student_id
    ]["name"].iloc[0]

    st.warning(f"Selected Student: {student_name}")

    confirm = st.checkbox(
        "I confirm that I want to delete this student.",
        key="confirm_delete"
    )

    if st.button("Delete Student", disabled=not confirm):

        conn = connect_db()
        cursor = conn.cursor()

        try:
            cursor.execute(
                "DELETE FROM students WHERE student_id=%s",
                (int(student_id),)
            )

            conn.commit()
            st.success("Student deleted successfully!")

            st.session_state.pop("delete_student_id", None)
            st.session_state.pop("confirm_delete", None)

            st.rerun()

        except Exception as e:
            conn.rollback()
            st.error(f"Unable to delete student: {e}")

        finally:
            cursor.close()
            conn.close()
