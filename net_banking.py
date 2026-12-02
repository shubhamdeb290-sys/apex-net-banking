import streamlit as st
import sqlite3
import hashlib
import random
from datetime import datetime

# --- DATABASE SETUP ---
def init_db():
    conn = sqlite3.connect("netbanking.db", check_same_thread=False)
    c = conn.cursor()
    # Users Table
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            account_no TEXT PRIMARY KEY,
            full_name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT NOT NULL,
            account_type TEXT NOT NULL,
            password_hash TEXT NOT NULL,
            balance REAL NOT NULL
        )
    ''')
    # Transactions Table
    c.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            account_no TEXT NOT NULL,
            type TEXT NOT NULL,
            amount REAL NOT NULL,
            description TEXT,
            timestamp TEXT NOT NULL
        )
    ''')
    conn.commit()
    return conn

conn = init_db()

# --- HELPER FUNCTIONS ---
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def generate_account_number():
    while True:
        acc_no = "NB" + str(random.randint(10000000, 99999999))
        c = conn.cursor()
        c.execute("SELECT account_no FROM users WHERE account_no = ?", (acc_no,))
        if not c.fetchone():
            return acc_no

def log_transaction(account_no, tx_type, amount, description):
    c = conn.cursor()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    c.execute(
        "INSERT INTO transactions (account_no, type, amount, description, timestamp) VALUES (?, ?, ?, ?, ?)",
        (account_no, tx_type, amount, description, timestamp)
    )
    conn.commit()

# --- NEW USER REGISTRATION MODEL ---
def register_user(full_name, email, phone, account_type, password, initial_deposit):
    c = conn.cursor()
    c.execute("SELECT email FROM users WHERE email = ?", (email,))
    if c.fetchone():
        return False, "An account with this email already exists."

    acc_no = generate_account_number()
    pw_hash = hash_password(password)

    c.execute(
        "INSERT INTO users VALUES (?, ?, ?, ?, ?, ?, ?)",
        (acc_no, full_name, email, phone, account_type, pw_hash, initial_deposit)
    )
    conn.commit()

    if initial_deposit > 0:
        log_transaction(acc_no, "CREDIT", initial_deposit, "Initial Account Opening Deposit")

    return True, acc_no

# --- AUTHENTICATION ---
def authenticate_user(email, password):
    c = conn.cursor()
    pw_hash = hash_password(password)
    c.execute("SELECT * FROM users WHERE email = ? AND password_hash = ?", (email, pw_hash))
    return c.fetchone()

# --- UI CONFIGURATION ---
st.set_page_config(page_title="Shubham Bank NetBanking", page_icon="🏦", layout="centered")

if "user" not in st.session_state:
    st.session_state.user = None

# --- LOGGED-IN DASHBOARD ---
if st.session_state.user:
    # Refresh user data from DB
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE account_no = ?", (st.session_state.user[0],))
    user = c.fetchone()
    st.session_state.user = user

    acc_no, full_name, email, phone, acc_type, _, balance = user

    st.sidebar.title(f"Welcome, {full_name.split()[0]}")
    st.sidebar.write(f"**Account No:** `{acc_no}`")
    st.sidebar.write(f"**Type:** {acc_type}")
    if st.sidebar.button("Logout", use_container_width=True):
        st.session_state.user = None
        st.rerun()

    st.title("🏦 NetBanking Dashboard")
    st.metric(label="Available Balance", value=f"₹ {balance:,.2f}")

    tab1, tab2, tab3 = st.tabs(["💸 Transfer Funds", "➕ Deposit Money", "📜 Statement"])

    # Tab 1: Transfer
    with tab1:
        with st.form("transfer_form"):
            recipient_acc = st.text_input("Recipient Account Number (e.g., NB12345678)")
            amount = st.number_input("Amount (₹)", min_value=1.0, step=100.0)
            remarks = st.text_input("Remarks (Optional)", value="Fund Transfer")
            submit_tx = st.form_submit_button("Send Money")

            if submit_tx:
                if recipient_acc == acc_no:
                    st.error("You cannot transfer money to your own account.")
                elif amount > balance:
                    st.error("Insufficient balance.")
                else:
                    c.execute("SELECT full_name, balance FROM users WHERE account_no = ?", (recipient_acc,))
                    recipient = c.fetchone()
                    if not recipient:
                        st.error("Recipient account number not found.")
                    else:
                        # Deduct from sender & add to receiver
                        c.execute("UPDATE users SET balance = balance - ? WHERE account_no = ?", (amount, acc_no))
                        c.execute("UPDATE users SET balance = balance + ? WHERE account_no = ?", (amount, recipient_acc))
                        conn.commit()

                        log_transaction(acc_no, "DEBIT", amount, f"Transfer to {recipient[0]} ({recipient_acc}) - {remarks}")
                        log_transaction(recipient_acc, "CREDIT", amount, f"Received from {full_name} ({acc_no}) - {remarks}")
                        st.success(f"Successfully transferred ₹ {amount:,.2f} to {recipient[0]}!")
                        st.rerun()

    # Tab 2: Deposit
    with tab2:
        with st.form("deposit_form"):
            dep_amount = st.number_input("Deposit Amount (₹)", min_value=10.0, step=500.0)
            submit_dep = st.form_submit_button("Deposit")
            if submit_dep:
                c.execute("UPDATE users SET balance = balance + ? WHERE account_no = ?", (dep_amount, acc_no))
                conn.commit()
                log_transaction(acc_no, "CREDIT", dep_amount, "Self Cash/Online Deposit")
                st.success(f"Deposited ₹ {dep_amount:,.2f} into your account.")
                st.rerun()

    # Tab 3: Transaction History
    with tab3:
        c.execute(
            "SELECT timestamp, type, amount, description FROM transactions WHERE account_no = ? ORDER BY id DESC",
            (acc_no,)
        )
        rows = c.fetchall()
        if rows:
            st.dataframe(
                rows,
                column_config={
                    "0": "Date & Time",
                    "1": "Type",
                    "2": st.column_config.NumberColumn("Amount (₹)", format="₹ %.2f"),
                    "3": "Description",
                },
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No transactions recorded yet.")

# --- LOGIN & NEW USER REGISTRATION VIEW ---
else:
    st.title("🏦 Shubham Bank NetBanking Portal")
    auth_mode = st.radio("Select Action", ["Login", "Open New Account"], horizontal=True)

    if auth_mode == "Login":
        with st.form("login_form"):
            email = st.text_input("Registered Email")
            password = st.text_input("Password", type="password")
            login_btn = st.form_submit_button("Login", use_container_width=True)

            if login_btn:
                user = authenticate_user(email, password)
                if user:
                    st.session_state.user = user
                    st.rerun()
                else:
                    st.error("Invalid email or password.")

    elif auth_mode == "Open New Account":
        st.subheader("New Customer Registration")
        with st.form("register_form"):
            full_name = st.text_input("Full Name")
            email = st.text_input("Email Address")
            phone = st.text_input("Mobile Number")
            account_type = st.selectbox("Account Type", ["Savings Account", "Current Account"])
            initial_deposit = st.number_input("Initial Deposit (₹)", min_value=500.0, value=1000.0, step=500.0)
            password = st.text_input("Create Password", type="password")
            confirm_pw = st.text_input("Confirm Password", type="password")
            reg_btn = st.form_submit_button("Create NetBanking Account", use_container_width=True)

            if reg_btn:
                if not all([full_name, email, phone, password]):
                    st.warning("Please fill in all required fields.")
                elif password != confirm_pw:
                    st.error("Passwords do not match.")
                elif len(password) < 6:
                    st.warning("Password must be at least 6 characters long.")
                else:
                    success, result = register_user(full_name, email, phone, account_type, password, initial_deposit)
                    if success:
                        st.success(f"Account created successfully! Your Account Number is **{result}**.")
                        st.info("Switch to the **Login** tab above to access your account.")
                    else:
                        st.error(result)
