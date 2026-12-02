import streamlit as st
import pandas as pd
from datetime import datetime
import random

# --- PAGE CONFIGURATION ---
st.set_page_config(page_title="Shubham Bank NetBanking  Portal", page_icon="🏦", layout="centered")

# --- INITIALIZE SESSION STATE (IN-MEMORY DATABASE) ---
if 'users' not in st.session_state:
    # Pre-populated demo account
    st.session_state.users = {
        "demo": {
            "password": "123",
            "name": "Rahul Sharma",
            "account_no": "1002003001",
            "balance": 25000.00,
            "transactions": [
                {"Date": "2026-12-01 10:30:00", "Type": "Credit", "Description": "Initial Deposit", "Amount": 25000.00, "Balance": 25000.00}
            ]
        }
    }

if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'current_user' not in st.session_state:
    st.session_state.current_user = None

# --- HELPER FUNCTIONS ---
def record_transaction(username, tx_type, description, amount):
    user = st.session_state.users[username]
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    user["transactions"].append({
        "Date": now,
        "Type": tx_type,
        "Description": description,
        "Amount": amount,
        "Balance": user["balance"]
    })

def generate_account_no():
    while True:
        acc = str(random.randint(1000000000, 9999999999))
        if not any(u["account_no"] == acc for u in st.session_state.users.values()):
            return acc

# --- VIEWS ---
def auth_screen():
    st.title("🏦 Welcome to SHUBHAM BANK ")
    tab1, tab2 = st.tabs(["Login", "Create New Account"])

    # LOGIN TAB
    with tab1:
        st.subheader("Login to Your Account")
        st.caption("Demo Account -> Username: `demo` | Password: `123`")
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Login", use_container_width=True)

            if submitted:
                users = st.session_state.users
                if username in users and users[username]["password"] == password:
                    st.session_state.logged_in = True
                    st.session_state.current_user = username
                    st.rerun()
                else:
                    st.error("Invalid username or password.")

    # CREATE ACCOUNT TAB
    with tab2:
        st.subheader("Open a New Bank Account")
        with st.form("register_form"):
            full_name = st.text_input("Full Name")
            new_username = st.text_input("Choose a Username")
            new_password = st.text_input("Choose a Password", type="password")
            initial_deposit = st.number_input("Initial Deposit (₹)", min_value=500.0, value=1000.0, step=100.0)
            reg_submitted = st.form_submit_button("Create Account", use_container_width=True)

            if reg_submitted:
                if not full_name or not new_username or not new_password:
                    st.error("All fields are required.")
                elif new_username in st.session_state.users:
                    st.error("Username already exists. Please choose another.")
                else:
                    acc_no = generate_account_no()
                    st.session_state.users[new_username] = {
                        "password": new_password,
                        "name": full_name,
                        "account_no": acc_no,
                        "balance": initial_deposit,
                        "transactions": []
                    }
                    record_transaction(new_username, "Credit", "Account Opening Deposit", initial_deposit)
                    st.success(f"Account created successfully! Your Account Number is **{acc_no}**. Please log in.")

def banking_dashboard():
    username = st.session_state.current_user
    user = st.session_state.users[username]

    # SIDEBAR NAVIGATION
    with st.sidebar:
        st.header(f"Hello, {user['name']}")
        st.write(f"**A/C No:** `{user['account_no']}`")
        st.divider()
        menu = st.radio(
            "Navigation",
            ["Dashboard & Statement", "Deposit Funds", "Withdraw Funds", "Transfer Funds"]
        )
        st.divider()
        if st.button("Logout", type="primary", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.current_user = None
            st.rerun()

    # TOP BALANCE METRIC
    st.title("NetBank Dashboard")
    st.metric(label="Available Balance", value=f"₹ {user['balance']:,.2f}")
    st.divider()

    # 1. BANK STATEMENT VIEW
    if menu == "Dashboard & Statement":
        st.subheader("📄 Bank Statement")
        if user["transactions"]:
            df = pd.DataFrame(user["transactions"])
            # Display newest transactions first
            df = df.iloc[::-1].reset_index(drop=True)
            st.dataframe(df, use_container_width=True, hide_index=True)
            
            # Download Statement as CSV
            csv = df.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="Download Statement (CSV)",
                data=csv,
                file_name=f"statement_{user['account_no']}.csv",
                mime="text/csv"
            )
        else:
            st.info("No transactions found.")

    # 2. DEPOSIT FUNDS VIEW
    elif menu == "Deposit Funds":
        st.subheader("💰 Deposit Funds")
        with st.form("deposit_form"):
            amount = st.number_input("Enter Amount to Deposit (₹)", min_value=1.0, step=100.0)
            remarks = st.text_input("Remarks (Optional)", value="Cash Deposit")
            submitted = st.form_submit_button("Deposit Money")

            if submitted:
                user["balance"] += amount
                record_transaction(username, "Credit", remarks, amount)
                st.success(f"₹ {amount:,.2f} deposited successfully!")
                st.rerun()

    # 3. WITHDRAW FUNDS VIEW
    elif menu == "Withdraw Funds":
        st.subheader("🏧 Withdraw Funds")
        with st.form("withdraw_form"):
            amount = st.number_input("Enter Amount to Withdraw (₹)", min_value=1.0, step=100.0)
            remarks = st.text_input("Remarks (Optional)", value="ATM / Self Withdrawal")
            submitted = st.form_submit_button("Withdraw Money")

            if submitted:
                if amount > user["balance"]:
                    st.error("Insufficient balance for this withdrawal.")
                else:
                    user["balance"] -= amount
                    record_transaction(username, "Debit", remarks, amount)
                    st.success(f"₹ {amount:,.2f} withdrawn successfully!")
                    st.rerun()

    # 4. TRANSFER FUNDS VIEW
    elif menu == "Transfer Funds":
        st.subheader("💸 Transfer Funds")
        with st.form("transfer_form"):
            target_acc = st.text_input("Recipient Account Number")
            amount = st.number_input("Amount to Transfer (₹)", min_value=1.0, step=100.0)
            remarks = st.text_input("Remarks", value="Fund Transfer")
            submitted = st.form_submit_button("Send Money")
             st.success(f"₹ {amount:,.2f} transfered successfully!")
            if submitted:
                if target_acc == user["account_no"]:
                    st.error("You cannot transfer funds to your own account.")
                elif amount > user["balance"]:
                    st.error("Insufficient balance.")
                else:
                    # Find recipient by account number
                    recipient_username = None
                    for u_name, u_data in st.session_state.users.items():
                        if u_data["account_no"] == target_acc:
                            recipient_username = u_name
                            break

                    if recipient_username:
                        # Deduct from sender
                        user["balance"] -= amount
                        record_transaction(username, "Debit", f"Transfer to {target_acc} ({remarks})", amount)

                        # Credit to receiver
                        recipient = st.session_state.users[recipient_username]
                        recipient["balance"] += amount
                        record_transaction(recipient_username, "Credit", f"Received from {user['account_no']} ({remarks})", amount)

                        st.success(f"Successfully transferred ₹ {amount:,.2f} to {recipient['name']} ({target_acc})!")
                        st.rerun()
                    else:
                        st.error("Recipient account number not found.")

# --- MAIN APP ROUTER ---
if st.session_state.logged_in:
    banking_dashboard()
else:
    auth_screen()
