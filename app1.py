import streamlit as st
import sqlite3
import pandas as pd

# ---------------- DATABASE ----------------

conn = sqlite3.connect(
    "leave_management.db",
    check_same_thread=False
)

cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users(
id INTEGER PRIMARY KEY AUTOINCREMENT,
username TEXT UNIQUE,
password TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS leaves(
id INTEGER PRIMARY KEY AUTOINCREMENT,
employee_name TEXT,
leave_type TEXT,
from_date TEXT,
to_date TEXT,
reason TEXT,
status TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS leave_balance(
employee_name TEXT PRIMARY KEY,
balance INTEGER
)
""")

cursor.execute("""
INSERT OR IGNORE INTO users(username,password)
VALUES('admin','admin123')
""")

conn.commit()

# ---------------- LOGIN ----------------

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if not st.session_state.logged_in:

    st.title("Employee Leave Management System")

    st.subheader("Login")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):

        cursor.execute(
            "SELECT * FROM users WHERE username=? AND password=?",
            (username, password)
        )

        user = cursor.fetchone()

        if user:
            st.session_state.logged_in = True
            st.success("Login Successful")
            st.rerun()

        else:
            st.error("Invalid Username or Password")

    st.stop()

# ---------------- MAIN APP ----------------

st.title("Employee Leave Management System")

menu = st.sidebar.selectbox(
    "Menu",
    [
        "Apply Leave",
        "View Leaves",
        "Leave Balance",
        "Admin Panel"
    ]
)

# ---------------- APPLY LEAVE ----------------

if menu == "Apply Leave":

    st.subheader("Apply Leave")

    name = st.text_input("Employee Name")

    leave_type = st.selectbox(
        "Leave Type",
        [
            "Casual Leave",
            "Sick Leave",
            "Emergency Leave"
        ]
    )

    from_date = st.date_input("From Date")
    to_date = st.date_input("To Date")

    reason = st.text_area("Reason")

    if st.button("Submit Leave"):

        cursor.execute(
            """
            INSERT INTO leaves
            (
            employee_name,
            leave_type,
            from_date,
            to_date,
            reason,
            status
            )
            VALUES (?,?,?,?,?,?)
            """,
            (
                name,
                leave_type,
                str(from_date),
                str(to_date),
                reason,
                "Pending"
            )
        )

        cursor.execute(
            """
            INSERT OR IGNORE INTO leave_balance
            (
            employee_name,
            balance
            )
            VALUES (?,?)
            """,
            (name, 20)
        )

        conn.commit()

        st.success("Leave Applied Successfully")

# ---------------- VIEW LEAVES ----------------

elif menu == "View Leaves":

    st.subheader("All Leave Requests")

    df = pd.read_sql_query(
        "SELECT * FROM leaves",
        conn
    )

    st.dataframe(df)

# ---------------- LEAVE BALANCE ----------------

elif menu == "Leave Balance":

    st.subheader("Employee Leave Balance")

    df = pd.read_sql_query(
        "SELECT * FROM leave_balance",
        conn
    )

    st.dataframe(df)

# ---------------- ADMIN PANEL ----------------

elif menu == "Admin Panel":

    st.subheader("Admin Panel")

    admin_password = st.text_input(
        "Enter Admin Password",
        type="password"
    )

    if admin_password != "admin123":

        st.warning(
            "Admin Password Required"
        )

        st.stop()

    st.success("Admin Access Granted")

    df = pd.read_sql_query(
        "SELECT * FROM leaves",
        conn
    )

    st.dataframe(df)

    leave_id = st.number_input(
        "Enter Leave ID",
        min_value=1,
        step=1
    )

    action = st.selectbox(
        "Select Action",
        [
            "Approved",
            "Rejected"
        ]
    )

    if st.button("Update Status"):

        cursor.execute(
            """
            UPDATE leaves
            SET status=?
            WHERE id=?
            """,
            (action, leave_id)
        )

        if action == "Approved":

            cursor.execute(
                """
                SELECT employee_name
                FROM leaves
                WHERE id=?
                """,
                (leave_id,)
            )

            employee = cursor.fetchone()

            if employee:

                cursor.execute(
                    """
                    UPDATE leave_balance
                    SET balance = balance - 1
                    WHERE employee_name=?
                    """,
                    (employee[0],)
                )

        conn.commit()

        st.success(
            f"Leave {action} Successfully"
        )

# ---------------- LOGOUT ----------------

if st.sidebar.button("Logout"):

    st.session_state.logged_in = False
    st.rerun()