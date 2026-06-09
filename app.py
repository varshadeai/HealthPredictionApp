import streamlit as st
import sqlite3
import pandas as pd
import re
from datetime import date
from prediction import predict_health

# ------------------------
# Page Configuration
# ------------------------
st.set_page_config(
    page_title="Health Prediction System",
    page_icon="🏥",
    layout="wide"
)

# ------------------------
# Database Connection
# ------------------------
conn = sqlite3.connect(
    "patients.db",
    check_same_thread=False
)

cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS patients(
id INTEGER PRIMARY KEY AUTOINCREMENT,
name TEXT,
dob TEXT,
email TEXT,
glucose REAL,
haemoglobin REAL,
cholesterol REAL,
remarks TEXT
)
""")

conn.commit()

# ------------------------
# Header
# ------------------------
st.title("🏥 Health Prediction System")
st.markdown("### AI Powered Health Risk Assessment")

# ------------------------
# Sidebar Menu
# ------------------------
menu = st.sidebar.selectbox(
    "Menu",
    [
        "Dashboard",
        "Create",
        "View",
        "Search",
        "Update",
        "Delete"
    ]
)

# =========================
# DASHBOARD
# =========================
if menu == "Dashboard":

    total_patients = cursor.execute(
        "SELECT COUNT(*) FROM patients"
    ).fetchone()[0]

    healthy = cursor.execute(
        """
        SELECT COUNT(*)
        FROM patients
        WHERE remarks='Healthy'
        """
    ).fetchone()[0]

    risk = cursor.execute(
        """
        SELECT COUNT(*)
        FROM patients
        WHERE remarks!='Healthy'
        """
    ).fetchone()[0]

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Total Patients",
            total_patients
        )

    with col2:
        st.metric(
            "Healthy Patients",
            healthy
        )

    with col3:
        st.metric(
            "High Risk Patients",
            risk
        )

# =========================
# CREATE
# =========================
elif menu == "Create":

    st.subheader("Add Patient")

    name = st.text_input("Full Name")

    dob = st.date_input(
        "Date of Birth",
        max_value=date.today()
    )

    email = st.text_input("Email Address")

    glucose = st.number_input(
        "Glucose",
        min_value=0.0
    )

    haemoglobin = st.number_input(
        "Haemoglobin",
        min_value=0.0
    )

    cholesterol = st.number_input(
        "Cholesterol",
        min_value=0.0
    )

    if st.button("Save Patient"):

        if not re.match(
            r"[^@]+@[^@]+\.[^@]+",
            email
        ):
            st.error("Invalid Email Address")

        elif dob > date.today():
            st.error(
                "Date of Birth cannot be future date"
            )

        else:

            remarks = predict_health(
                glucose,
                haemoglobin,
                cholesterol
            )

            cursor.execute("""
            INSERT INTO patients
            (
            name,
            dob,
            email,
            glucose,
            haemoglobin,
            cholesterol,
            remarks
            )
            VALUES
            (
            ?,?,?,?,?,?,?
            )
            """,
            (
                name,
                str(dob),
                email,
                glucose,
                haemoglobin,
                cholesterol,
                remarks
            ))

            conn.commit()

            st.success(
                "Patient Saved Successfully"
            )

            st.info(
                f"AI Prediction: {remarks}"
            )

# =========================
# VIEW
# =========================
elif menu == "View":

    st.subheader("Patient Records")

    df = pd.read_sql(
        "SELECT * FROM patients",
        conn
    )

    st.dataframe(
        df,
        use_container_width=True
    )

    csv = df.to_csv(
        index=False
    )

    st.download_button(
        "Download CSV",
        csv,
        "patients.csv",
        "text/csv"
    )

# =========================
# SEARCH
# =========================
elif menu == "Search":

    st.subheader("Search Patient")

    search_name = st.text_input(
        "Enter Patient Name"
    )

    if st.button("Search"):

        query = """
        SELECT *
        FROM patients
        WHERE name LIKE ?
        """

        df = pd.read_sql(
            query,
            conn,
            params=(
                f"%{search_name}%",
            )
        )

        st.dataframe(
            df,
            use_container_width=True
        )

# =========================
# UPDATE
# =========================
elif menu == "Update":

    st.subheader("Update Patient")

    patient_id = st.number_input(
        "Patient ID",
        min_value=1,
        step=1
    )

    cursor.execute(
        """
        SELECT *
        FROM patients
        WHERE id=?
        """,
        (patient_id,)
    )

    patient = cursor.fetchone()

    if patient:

        name = st.text_input(
            "Name",
            value=patient[1]
        )

        dob = st.text_input(
            "DOB",
            value=patient[2]
        )

        email = st.text_input(
            "Email",
            value=patient[3]
        )

        glucose = st.number_input(
            "Glucose",
            value=float(patient[4])
        )

        haemoglobin = st.number_input(
            "Haemoglobin",
            value=float(patient[5])
        )

        cholesterol = st.number_input(
            "Cholesterol",
            value=float(patient[6])
        )

        if st.button(
            "Update Patient"
        ):

            remarks = predict_health(
                glucose,
                haemoglobin,
                cholesterol
            )

            cursor.execute("""
            UPDATE patients
            SET
            name=?,
            dob=?,
            email=?,
            glucose=?,
            haemoglobin=?,
            cholesterol=?,
            remarks=?
            WHERE id=?
            """,
            (
                name,
                dob,
                email,
                glucose,
                haemoglobin,
                cholesterol,
                remarks,
                patient_id
            ))

            conn.commit()

            st.success(
                "Patient Updated Successfully"
            )

# =========================
# DELETE
# =========================
elif menu == "Delete":

    st.subheader("Delete Patient")

    patient_id = st.number_input(
        "Patient ID",
        min_value=1,
        step=1
    )

    if st.button(
        "Delete Patient"
    ):

        cursor.execute(
            """
            DELETE FROM patients
            WHERE id=?
            """,
            (patient_id,)
        )

        conn.commit()

        st.success(
            "Patient Deleted Successfully"
        )