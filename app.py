import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from fpdf import FPDF
import psycopg2
from datetime import date
from utils import calculate_salary, generate_payslip, get_connection

# ---------------------------
# Database connection
# ---------------------------
conn = get_connection()
cursor = conn.cursor()

# ---------------------------
# Authentication
# ---------------------------
def login():
    st.title("Payroll System Login")
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")
    if st.button("Login"):
        cursor.execute("SELECT role FROM users WHERE username=%s AND password=%s", (username, password))
        result = cursor.fetchone()
        if result:
            st.session_state['role'] = result[0]
            st.success(f"Logged in as {result[0]}")
        else:
            st.error("Invalid credentials")

# ---------------------------
# Employee Management
# ---------------------------
def employee_management():
    st.subheader("Employee Management")
    df = pd.read_sql("SELECT * FROM employees", conn)
    st.dataframe(df)
    if st.session_state['role'] == 'Admin':
        st.markdown("### Add Employee")
        with st.form("add_emp"):
            name = st.text_input("Name")
            emp_type = st.selectbox("Type", ["Full-Time","Part-Time","Contract"])
            salary = st.number_input("Salary (Full-Time)", value=0.0)
            hourly = st.number_input("Hourly Rate (Part-Time)", value=0.0)
            contract = st.number_input("Contract Amount (Contract)", value=0.0)
            bonus = st.number_input("Bonus", value=0.0)
            deductions = st.number_input("Deductions", value=0.0)
            submitted = st.form_submit_button("Add Employee")
            if submitted:
                cursor.execute(
                    "INSERT INTO employees(name,type,salary,hourly_rate,contract_amount,bonus,deductions) VALUES (%s,%s,%s,%s,%s,%s,%s)",
                    (name, emp_type, salary, hourly, contract, bonus, deductions)
                )
                conn.commit()
                st.success(f"{name} added!")
                st.experimental_rerun()

# ---------------------------
# Attendance Tracking
# ---------------------------
def attendance_tracking():
    st.subheader("Attendance Tracking (Part-Time)")
    df = pd.read_sql("SELECT * FROM employees WHERE type='Part-Time'", conn)
    st.dataframe(df)
    if st.session_state['role'] == 'Admin':
        with st.form("attendance_form"):
            emp_id = st.number_input("Employee ID", value=0)
            work_date = st.date_input("Date")
            hours = st.number_input("Hours Worked", value=0.0)
            submitted = st.form_submit_button("Mark Attendance")
            if submitted:
                cursor.execute("INSERT INTO attendance(emp_id,work_date,hours_worked) VALUES (%s,%s,%s)", (emp_id, work_date, hours))
                conn.commit()
                st.success("Attendance marked!")

# ---------------------------
# Analytics
# ---------------------------
def analytics():
    st.subheader("Salary Analytics")
    df = pd.read_sql("SELECT * FROM employees", conn)
    totals = {}
    for t in ["Full-Time","Part-Time","Contract"]:
        total = sum([calculate_salary(emp) for emp in df[df['type']==t].to_dict('records')])
        totals[t] = total
    fig, ax = plt.subplots()
    ax.bar(totals.keys(), totals.values(), color=['#1f77b4','#ff7f0e','#2ca02c'])
    ax.set_ylabel("Total Salary Paid")
    st.pyplot(fig)

# ---------------------------
# Reports
# ---------------------------
def reports():
    st.subheader("Export Reports")
    if st.button("Export CSV"):
        df = pd.read_sql("SELECT * FROM employees", conn)
        df.to_csv("employees.csv", index=False)
        st.success("CSV exported!")

    if st.button("Export PDF"):
        df = pd.read_sql("SELECT * FROM employees", conn)
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", size=12)
        for _, emp in df.iterrows():
            pdf.multi_cell(0, 8, generate_payslip(emp))
        pdf.output("payslips.pdf")
        st.success("PDF exported!")

# ---------------------------
# Main
# ---------------------------
if 'role' not in st.session_state:
    login()
else:
    st.sidebar.title("Menu")
    page = st.sidebar.radio("Go to", ["Employees","Attendance","Analytics","Reports"])
    if page=="Employees":
        employee_management()
    elif page=="Attendance":
        attendance_tracking()
    elif page=="Analytics":
        analytics()
    elif page=="Reports":
        reports()
