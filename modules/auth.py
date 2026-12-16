
import streamlit as st
import hashlib
import secrets
import hmac
import re

from database import connect_db


def hash_password(password):
    salt = secrets.token_hex(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        200000
    )

    return salt + "$" + password_hash.hex()


def verify_password(password, stored_hash):
    try:
        salt, original_hash = stored_hash.split("$")

        new_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode(),
            salt.encode(),
            200000
        ).hex()

        return hmac.compare_digest(new_hash, original_hash)

    except (ValueError, AttributeError):
        return False


def register_student():

    st.subheader("Student Registration")

    with st.form("student_registration_form"):

        student_id = st.number_input(
            "Student ID",
            min_value=1,
            step=1
        )

        email = st.text_input("Registered Email")

        password = st.text_input(
            "Create Password",
            type="password"
        )

        confirm_password = st.text_input(
            "Confirm Password",
            type="password"
        )

        submitted = st.form_submit_button("Register")

    if submitted:

        email = email.strip().lower()

        if not email or not re.match(
            r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
            email
        ):
            st.error("Please enter a valid email address.")

        elif len(password) < 8:
            st.error("Password must contain at least 8 characters.")

        elif password != confirm_password:
            st.error("Passwords do not match.")

        else:

            conn = connect_db()
            cursor = conn.cursor()

            try:
                cursor.execute("""
                    SELECT student_id
                    FROM students
                    WHERE student_id = %s
                    AND LOWER(TRIM(email)) = %s
                """, (int(student_id), email))

                student = cursor.fetchone()

                if student is None:
                    st.error(
                        "Student ID and email do not match our records."
                    )

                else:
                    cursor.execute("""
                        SELECT user_id
                        FROM users
                        WHERE LOWER(email) = %s
                    """, (email,))

                    existing_user = cursor.fetchone()

                    if existing_user:
                        st.error(
                            "An account with this email already exists."
                        )

                    else:
                        password_hash = hash_password(password)

                        cursor.execute("""
                            INSERT INTO users
                            (email, password_hash, role, student_id)
                            VALUES (%s, %s, 'student', %s)
                        """, (
                            email,
                            password_hash,
                            int(student_id)
                        ))

                        conn.commit()

                        st.success(
                            "Registration successful! You can now log in."
                        )

            except Exception as e:
                conn.rollback()
                st.error(f"Registration failed: {e}")

            finally:
                cursor.close()
                conn.close()


def login_user():

    st.subheader("Login")

    with st.form("login_form"):

        email = st.text_input("Email")

        password = st.text_input(
            "Password",
            type="password"
        )

        submitted = st.form_submit_button("Login")

    if submitted:

        email = email.strip().lower()

        if not email or not password:
            st.error("Please enter both email and password.")

        else:

            conn = connect_db()
            cursor = conn.cursor()

            try:
                cursor.execute("""
                    SELECT user_id, email, password_hash, role, student_id
                    FROM users
                    WHERE LOWER(email) = %s
                """, (email,))

                user = cursor.fetchone()

            except Exception as e:
                st.error(f"Login error: {e}")
                user = None

            finally:
                cursor.close()
                conn.close()

            if user and verify_password(password, user[2]):

                st.session_state.logged_in = True
                st.session_state.user_id = user[0]
                st.session_state.user_email = user[1]
                st.session_state.user_role = user[3]
                st.session_state.student_id = user[4]

                st.success("Login successful!")
                st.rerun()

            else:
                st.error("Invalid email or password.")


def logout_user():

    for key in [
        "logged_in",
        "user_id",
        "user_email",
        "user_role",
        "student_id"
    ]:
        st.session_state.pop(key, None)

    st.rerun()
