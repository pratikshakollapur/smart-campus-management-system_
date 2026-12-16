
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

from database import connect_db
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score


def prepare_risk_dataset():

    conn = connect_db()

    try:
        df = pd.read_sql_query("""
            SELECT
                students.student_id,
                students.name,

                COALESCE(academic.avg_percentage, 0)
                    AS academic_percentage,

                COALESCE(attendance.attendance_percentage, 0)
                    AS attendance_percentage

            FROM students

            LEFT JOIN (
                SELECT
                    student_id,
                    SUM(marks_obtained) * 100.0 /
                    NULLIF(SUM(total_marks), 0) AS avg_percentage
                FROM academic_records
                GROUP BY student_id
            ) AS academic

            ON students.student_id = academic.student_id

            LEFT JOIN (
                SELECT
                    student_id,
                    SUM(
                        CASE
                            WHEN status IN ('Present', 'Late')
                            THEN 1 ELSE 0
                        END
                    ) * 100.0 / NULLIF(COUNT(*), 0)
                    AS attendance_percentage
                FROM attendance
                GROUP BY student_id
            ) AS attendance

            ON students.student_id = attendance.student_id

            ORDER BY students.student_id

        """, conn)

    finally:
        conn.close()

    return df


def assign_risk_category(row):

    marks = row["academic_percentage"]
    attendance = row["attendance_percentage"]

    if marks < 60 or attendance < 60:
        return "High"

    elif marks < 80 or attendance < 85:
        return "Medium"

    else:
        return "Low"


def train_risk_model(df):

    df = df.copy()

    df["risk_category"] = df.apply(
        assign_risk_category,
        axis=1
    )

    X = df[
        ["academic_percentage", "attendance_percentage"]
    ]

    y = df["risk_category"]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42,
        stratify=y
    )

    test_model = DecisionTreeClassifier(
        max_depth=3,
        random_state=42
    )

    test_model.fit(X_train, y_train)

    predictions = test_model.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)

    # Train final model using all available records
    model = DecisionTreeClassifier(
        max_depth=3,
        random_state=42
    )

    model.fit(X, y)

    df["predicted_risk"] = model.predict(X)

    return df, accuracy


def view_risk_dataset():

    st.subheader("Student Performance Dataset")

    df = prepare_risk_dataset()

    if df.empty:
        st.info("No student records available.")
        return

    st.dataframe(
        df,
        width="stretch",
        hide_index=True
    )


def predict_student_risk():

    st.subheader("AI-Based Academic Risk Prediction")

    df = prepare_risk_dataset()

    if len(df) < 10:
        st.warning("At least 10 student records are required.")
        return

    df, accuracy = train_risk_model(df)

    st.metric(
        "Model Testing Accuracy",
        f"{accuracy * 100:.2f}%"
    )

    st.write("### Student Risk Analysis")

    display_df = df[
        [
            "student_id",
            "name",
            "academic_percentage",
            "attendance_percentage",
            "predicted_risk"
        ]
    ].copy()

    display_df.columns = [
        "Student ID",
        "Student Name",
        "Academic Percentage",
        "Attendance Percentage",
        "Predicted Risk"
    ]

    st.dataframe(
        display_df,
        width="stretch",
        hide_index=True
    )

    st.write("### Risk Category Distribution")

    risk_counts = (
        df["predicted_risk"]
        .value_counts()
        .reindex(["Low", "Medium", "High"], fill_value=0)
    )

    st.bar_chart(risk_counts)

    st.info(
        "These predictions are based on a Decision Tree model "
        "trained using simulated student data and rule-generated "
        "risk categories. They are for demonstration purposes."
    )


def individual_student_report():

    st.subheader("Individual Student Risk Report")

    df = prepare_risk_dataset()

    if len(df) < 10:
        st.warning("At least 10 student records are required.")
        return

    df, accuracy = train_risk_model(df)

    selected_student = st.selectbox(
        "Select Student",
        df["student_id"].tolist(),
        format_func=lambda x: (
            f"{x} - {df.loc[df['student_id'] == x, 'name'].iloc[0]}"
        )
    )

    student = df[df["student_id"] == selected_student].iloc[0]

    risk = student["predicted_risk"]

    st.write("### Student Details")

    st.write("**Name:**", student["name"])
    st.write("**Student ID:**", student["student_id"])

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Academic Percentage",
            f"{student['academic_percentage']:.2f}%"
        )

    with col2:
        st.metric(
            "Attendance Percentage",
            f"{student['attendance_percentage']:.2f}%"
        )

    st.write("### Predicted Risk Category")

    st.write("### 📌 Recommended Actions")

    if risk == "High":

        st.error(
            "High Risk: This student needs immediate academic attention."
        )

        st.write("- Arrange additional academic support.")
        st.write("- Monitor attendance regularly.")
        st.write("- Schedule meetings with the student.")

    elif risk == "Medium":

        st.warning(
            "Medium Risk: This student needs regular monitoring."
        )

        st.write("- Encourage consistent attendance.")
        st.write("- Provide support in weaker subjects.")
        st.write("- Review academic progress regularly.")

    else:

        st.success(
            "Low Risk: This student is performing well."
        )

        st.write("- Maintain current academic performance.")
        st.write("- Encourage participation in activities.")
        st.write("- Continue regular performance monitoring.")


def risk_analysis_dashboard():

    st.subheader("📊 Academic Risk Analysis Dashboard")

    df = prepare_risk_dataset()

    if len(df) < 10:
        st.warning("At least 10 student records are required.")
        return

    df, accuracy = train_risk_model(df)

    risk_counts = (
        df["predicted_risk"]
        .value_counts()
        .reindex(["Low", "Medium", "High"], fill_value=0)
    )

    # Summary metrics
    st.write("### Student Risk Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric("🟢 Low Risk", risk_counts["Low"])
    col2.metric("🟡 Medium Risk", risk_counts["Medium"])
    col3.metric("🔴 High Risk", risk_counts["High"])

    st.divider()

    # Charts side by side
    col1, col2 = st.columns(2)

    # Chart 1: Doughnut chart
    with col1:

        st.write("### Risk Distribution")

        fig1, ax1 = plt.subplots(figsize=(5, 3.5))

        colors = ["#2ECC71", "#F1C40F", "#E74C3C"]

        wedges, texts, autotexts = ax1.pie(
            risk_counts.values,
            labels=risk_counts.index,
            autopct="%1.1f%%",
            colors=colors,
            startangle=90,
            pctdistance=0.75,
            wedgeprops={
                "width": 0.42,
                "edgecolor": "white",
                "linewidth": 2
            }
        )

        for text in autotexts:
            text.set_fontsize(9)
            text.set_fontweight("bold")

        ax1.set_title(
            "Student Risk Categories",
            fontsize=12,
            fontweight="bold"
        )

        ax1.axis("equal")

        fig1.tight_layout()

        st.pyplot(fig1, width="stretch")
        plt.close(fig1)

    # Chart 2: Scatter plot
    with col2:

        st.write("### Academic vs Attendance")

        fig2, ax2 = plt.subplots(figsize=(5, 3.5))

        colors_map = {
            "Low": "#2ECC71",
            "Medium": "#F1C40F",
            "High": "#E74C3C"
        }

        for category in ["Low", "Medium", "High"]:

            category_data = df[
                df["predicted_risk"] == category
            ]

            ax2.scatter(
                category_data["academic_percentage"],
                category_data["attendance_percentage"],
                label=category,
                color=colors_map[category],
                s=65,
                alpha=0.8,
                edgecolors="white",
                linewidth=0.7
            )

        ax2.set_xlabel("Academic Percentage (%)")
        ax2.set_ylabel("Attendance Percentage (%)")

        ax2.set_title(
            "Student Performance Analysis",
            fontsize=12,
            fontweight="bold"
        )

        ax2.set_xlim(0, 105)
        ax2.set_ylim(0, 105)

        ax2.legend(title="Risk Category", fontsize=8)

        ax2.grid(
            True,
            linestyle="--",
            alpha=0.3
        )

        fig2.tight_layout()

        st.pyplot(fig2, width="stretch")
        plt.close(fig2)

    st.divider()

    # Chart 3: Average academic performance
    st.write("### Average Academic Performance by Risk")

    average_marks = (
        df.groupby("predicted_risk")["academic_percentage"]
        .mean()
        .reindex(["Low", "Medium", "High"])
    )

    st.bar_chart(
        average_marks,
        height=280,
        width="stretch",
        color="#3498DB"
    )

    st.caption(
        "All analysis is based on simulated student data "
        "and demonstration risk categories."
    )
