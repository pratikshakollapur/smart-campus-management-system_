
import streamlit as st
import psycopg2

try:
    conn = psycopg2.connect(
        st.secrets["DATABASE_URL"],
        connect_timeout=15
    )

    cursor = conn.cursor()
    cursor.execute("SELECT version();")

    print("Supabase connection successful!")
    print(cursor.fetchone()[0])

    cursor.close()
    conn.close()

except Exception as e:
    print("Connection failed:", e)
