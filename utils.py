import os
import psycopg2

def get_connection():
    conn = psycopg2.connect(
        host=os.environ.get("POSTGRES_HOST"),
        database=os.environ.get("POSTGRES_DB"),
        user=os.environ.get("POSTGRES_USER"),
        password=os.environ.get("POSTGRES_PASSWORD"),
        sslmode='require'
    )
    return conn

def calculate_salary(emp):
    emp_type = emp['type']
    bonus = emp['bonus'] or 0
    deductions = emp['deductions'] or 0
    if emp_type == 'Full-Time':
        gross = emp['salary'] + bonus - deductions
    elif emp_type == 'Part-Time':
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT SUM(hours_worked) FROM attendance WHERE emp_id=%s", (emp['id'],))
        hours = cursor.fetchone()[0] or 0
        gross = hours * emp['hourly_rate'] + bonus - deductions
    else:
        gross = emp['contract_amount'] + bonus - deductions
    tax = 0.1 * gross if gross > 50000 else 0
    return gross - tax

def generate_payslip(emp):
    net_salary = calculate_salary(emp)
    return f"""
--- Payslip ---
ID: {emp['id']}
Name: {emp['name']}
Type: {emp['type']}
Bonus: {emp['bonus']}
Deductions: {emp['deductions']}
Net Salary: {net_salary}
"""
