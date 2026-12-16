
import streamlit as st
import pandas as pd
import plotly.express as px
from database import connect_db


def add_academic_record():
    st.subheader("Add Academic Record")

    conn = connect_db()

    try:
        students = pd.read_sql_query(
            "SELECT student_id, name FROM students ORDER BY student_id",
            conn
        )
    finally:
        conn.close()

    if students.empty:
        st.info("Please add students first.")
        return

    student_options = {
        f"{row['student_id']} - {row['name']}": row['student_id']
        for _, row in students.iterrows()
    }

    with st.form("academic_form", clear_on_submit=True):

        selected_student = st.selectbox(
            "Select Student",
            list(student_options.keys())
        )

        subject = st.text_input("Subject Name")

        exam_name = st.selectbox(
            "Exam Name",
            ["Internal 1", "Internal 2", "Semester Exam", "Practical"]
        )

        total_marks = st.number_input(
            "Total Marks",
            min_value=1.0,
            step=1.0
        )

        marks_obtained = st.number_input(
            "Marks Obtained",
            min_value=0.0,
            step=1.0
        )

        exam_date = st.date_input("Exam Date")

        submitted = st.form_submit_button("Save Academic Record")

    if submitted:

        if not subject.strip():
            st.error("Please enter the subject name.")

        elif marks_obtained > total_marks:
            st.error("Obtained marks cannot exceed total marks.")

        else:
            student_id = student_options[selected_student]

            conn = connect_db()
            cursor = conn.cursor()

            try:
                cursor.execute("""
                    INSERT INTO academic_records
                    (student_id, subject, exam_name,
                     total_marks, marks_obtained, exam_date)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, (
                    student_id,
                    subject.strip(),
                    exam_name,
                    total_marks,
                    marks_obtained,
                    str(exam_date)
                ))

                conn.commit()
                st.success("Academic record saved successfully!")

            except Exception as e:
                conn.rollback()
                st.error(f"Unable to save academic record: {e}")

            finally:
                cursor.close()
                conn.close()


def view_academic_records():

    st.subheader("View Academic Records")

    conn = connect_db()

    try:
        df = pd.read_sql_query("""
            SELECT
                academic_records.academic_id,
                students.student_id,
                students.name,
                academic_records.subject,
                academic_records.exam_name,
                academic_records.total_marks,
                academic_records.marks_obtained,
                ROUND(
                    academic_records.marks_obtained * 100.0 /
                    academic_records.total_marks, 2
                ) AS percentage,
                academic_records.exam_date
            FROM academic_records
            JOIN students
            ON academic_records.student_id = students.student_id
            ORDER BY academic_records.exam_date DESC
        """, conn)
    finally:
        conn.close()

    if df.empty:
        st.info("No academic records available.")
        return

    student_options = ["All Students"] + sorted(
        df["name"].unique().tolist()
    )

    selected_student = st.selectbox(
        "Filter by Student",
        student_options
    )

    subject_options = ["All Subjects"] + sorted(
        df["subject"].unique().tolist()
    )

    selected_subject = st.selectbox(
        "Filter by Subject",
        subject_options
    )

    exam_options = ["All Exams"] + sorted(
        df["exam_name"].unique().tolist()
    )

    selected_exam = st.selectbox(
        "Filter by Exam",
        exam_options
    )

    if selected_student != "All Students":
        df = df[df["name"] == selected_student]

    if selected_subject != "All Subjects":
        df = df[df["subject"] == selected_subject]

    if selected_exam != "All Exams":
        df = df[df["exam_name"] == selected_exam]

    if df.empty:
        st.warning("No academic records match the selected filters.")
    else:
        st.dataframe(
            df,
            width="stretch",
            hide_index=True
        )

        st.download_button(
            label="📥 Download Academic Report",
            data=df.to_csv(index=False),
            file_name="academic_performance_report.csv",
            mime="text/csv"
        )

        st.success(
            f"Total matching academic records: {len(df)}"
        )


def update_academic_record():
    st.subheader("Update Academic Record")

    conn = connect_db()

    try:
        df = pd.read_sql_query("""
            SELECT academic_id, student_id, subject, exam_name,
                   total_marks, marks_obtained, exam_date
            FROM academic_records
            ORDER BY academic_id
        """, conn)
    finally:
        conn.close()

    if df.empty:
        st.info("No academic records available.")
        return

    record_options = {
        f"{row['academic_id']} - Student {row['student_id']} - {row['subject']} ({row['exam_name']})": row['academic_id']
        for _, row in df.iterrows()
    }

    selected_record = st.selectbox(
        "Select Academic Record",
        list(record_options.keys()),
        key="update_academic_selection"
    )

    academic_id = record_options[selected_record]
    record = df[df["academic_id"] == academic_id].iloc[0]

    with st.form("update_academic_form"):

        st.write(f"Editing Academic Record: {academic_id}")

        subject = st.text_input(
            "Subject Name",
            value=record["subject"]
        )

        exam_names = [
            "Internal 1", "Internal 2", "Semester Exam", "Practical"
        ]

        exam_name = st.selectbox(
            "Exam Name",
            exam_names,
            index=exam_names.index(record["exam_name"])
        )

        total_marks = st.number_input(
            "Total Marks",
            min_value=1.0,
            value=float(record["total_marks"]),
            step=1.0
        )

        marks_obtained = st.number_input(
            "Marks Obtained",
            min_value=0.0,
            value=float(record["marks_obtained"]),
            step=1.0
        )

        exam_date = st.date_input(
            "Exam Date",
            value=pd.to_datetime(record["exam_date"]).date()
        )

        submitted = st.form_submit_button("Update Record")

    if submitted:

        if not subject.strip():
            st.error("Please enter the subject name.")

        elif marks_obtained > total_marks:
            st.error("Obtained marks cannot exceed total marks.")

        else:
            conn = connect_db()
            cursor = conn.cursor()

            try:
                cursor.execute("""
                    UPDATE academic_records
                    SET subject=%s,
                        exam_name=%s,
                        total_marks=%s,
                        marks_obtained=%s,
                        exam_date=%s
                    WHERE academic_id=%s
                """, (
                    subject.strip(),
                    exam_name,
                    total_marks,
                    marks_obtained,
                    str(exam_date),
                    academic_id
                ))

                conn.commit()
                st.success("Academic record updated successfully!")

            except Exception as e:
                conn.rollback()
                st.error(f"Unable to update record: {e}")

            finally:
                cursor.close()
                conn.close()


def delete_academic_record():
    st.subheader("Delete Academic Record")

    conn = connect_db()

    try:
        df = pd.read_sql_query("""
            SELECT academic_id, student_id, subject, exam_name
            FROM academic_records
            ORDER BY academic_id
        """, conn)
    finally:
        conn.close()

    if df.empty:
        st.info("No academic records available.")
        return

    record_options = {
        f"{row['academic_id']} - Student {row['student_id']} - {row['subject']} ({row['exam_name']})": row['academic_id']
        for _, row in df.iterrows()
    }

    selected_record = st.selectbox(
        "Select Record to Delete",
        list(record_options.keys()),
        key="delete_academic_selection"
    )

    academic_id = record_options[selected_record]

    confirm = st.checkbox(
        "I confirm that I want to delete this record.",
        key="confirm_academic_delete"
    )

    if st.button("Delete Academic Record", disabled=not confirm):

        conn = connect_db()
        cursor = conn.cursor()

        try:
            cursor.execute(
                "DELETE FROM academic_records WHERE academic_id=%s",
                (academic_id,)
            )

            conn.commit()
            st.success("Academic record deleted successfully!")

            st.session_state.pop("delete_academic_selection", None)
            st.session_state.pop("confirm_academic_delete", None)

            st.rerun()

        except Exception as e:
            conn.rollback()
            st.error(f"Unable to delete record: {e}")

        finally:
            cursor.close()
            conn.close()


def academic_analysis():
    st.subheader("Academic Performance Analysis")

    conn = connect_db()

    try:
        df = pd.read_sql_query("""
            SELECT
                students.student_id,
                students.name,
                academic_records.subject,
                academic_records.exam_name,
                academic_records.total_marks,
                academic_records.marks_obtained,
                (
                    academic_records.marks_obtained * 100.0 /
                    academic_records.total_marks
                ) AS percentage
            FROM academic_records
            JOIN students
            ON academic_records.student_id = students.student_id
        """, conn)
    finally:
        conn.close()

    if df.empty:
        st.info("No academic records available for analysis.")
        return

    total_records = len(df)
    average_percentage = df["percentage"].mean()

    col1, col2 = st.columns(2)

    col1.metric("Total Academic Records", total_records)
    col2.metric("Overall Average", f"{average_percentage:.2f}%")

    # Top Exam Record
    st.subheader("Top Exam Record")

    topper = df.loc[df["percentage"].idxmax()]

    st.write(f"**Student:** {topper['name']}")
    st.write(f"**Subject:** {topper['subject']}")
    st.write(f"**Exam:** {topper['exam_name']}")
    st.write(f"**Percentage:** {topper['percentage']:.2f}%")

    # Student-wise average
    st.subheader("Overall Student Performance")

    student_performance = (
        df.groupby(["student_id", "name"])
        .agg(
            total_marks_obtained=("marks_obtained", "sum"),
            total_maximum_marks=("total_marks", "sum")
        )
        .reset_index()
    )

    student_performance["average_percentage"] = (
        student_performance["total_marks_obtained"] * 100 /
        student_performance["total_maximum_marks"]
    )

    student_performance = student_performance.sort_values(
        by="average_percentage",
        ascending=False
    )

    st.dataframe(
        student_performance[
            ["student_id", "name", "average_percentage"]
        ],
        width="stretch",
        hide_index=True
    )

    # Overall Topper
    st.subheader("Overall Topper")

    overall_topper = student_performance.iloc[0]

    st.success(
        f"🏆 {overall_topper['name']} "
        f"({overall_topper['average_percentage']:.2f}%)"
    )

    # Subject-wise Performance
    st.subheader("Subject-wise Average Performance")

    subject_performance = (
        df.groupby("subject")["percentage"]
        .mean()
        .reset_index()
    )

    subject_performance.columns = [
        "Subject",
        "Average Percentage"
    ]

    st.bar_chart(
        subject_performance,
        x="Subject",
        y="Average Percentage"
    )

    # Student-wise performance comparison
    st.write("### 📊 Student-wise Academic Performance")

    student_comparison = (
        df.groupby("name")
        .apply(
            lambda x: (
                x["marks_obtained"].sum() /
                x["total_marks"].sum()
            ) * 100
        )
        .sort_values(ascending=False)
    )

    st.bar_chart(
        student_comparison,
        height=350,
        color="#3498DB"
    )

    # Student Performance Deviation Dot Chart
    st.subheader("Student Performance Deviation")

    deviation_data = (
        df.groupby(["student_id", "name"])
        .agg(
            total_obtained=("marks_obtained", "sum"),
            total_maximum=("total_marks", "sum")
        )
        .reset_index()
    )

    deviation_data["average_percentage"] = (
        deviation_data["total_obtained"] * 100 /
        deviation_data["total_maximum"]
    )

    mean_value = deviation_data["average_percentage"].mean()
    std_value = deviation_data["average_percentage"].std()

    deviation_data["deviation"] = (
        deviation_data["average_percentage"] - mean_value
    )

    def get_performance_color(value):
        if value < -std_value:
            return "Significantly Below Average"
        elif value < 0:
            return "Below Average"
        elif value <= std_value:
            return "Near Average"
        else:
            return "Above Average"

    deviation_data["Performance"] = (
        deviation_data["deviation"].apply(get_performance_color)
    )

    fig = px.strip(
        deviation_data,
        x="deviation",
        y=[""] * len(deviation_data),
        color="Performance",
        hover_data={
            "name": True,
            "average_percentage": ":.2f",
            "deviation": ":.2f",
            "Performance": True
        },
        color_discrete_map={
            "Significantly Below Average": "#EF4444",
            "Below Average": "#F59E0B",
            "Near Average": "#3B82F6",
            "Above Average": "#10B981"
        }
    )

    fig.update_traces(
        marker=dict(size=7, opacity=0.85),
        jitter=0.35
    )

    fig.add_vline(
        x=0,
        line_color="#FFFFFF",
        line_width=2,
        annotation_text="Mean",
        annotation_position="top"
    )

    fig.add_vline(
        x=-std_value,
        line_dash="dash",
        line_color="#F59E0B",
        annotation_text="-1 SD"
    )

    fig.add_vline(
        x=std_value,
        line_dash="dash",
        line_color="#10B981",
        annotation_text="+1 SD"
    )

    fig.update_layout(
        height=260,
        template="plotly_dark",
        title="How Student Performance Deviates from the Class Mean",
        xaxis_title="Deviation from Mean (%)",
        yaxis_title="",
        showlegend=True,
        plot_bgcolor="#111827",
        paper_bgcolor="#111827",
        margin=dict(l=20, r=20, t=65, b=45),
        yaxis=dict(
            showticklabels=False,
            showgrid=False,
            zeroline=False
        ),
        xaxis=dict(
            showgrid=True,
            gridcolor="#374151",
            zeroline=False
        ),
        legend_title_text="Performance Category"
    )

    st.plotly_chart(fig, width="stretch")
