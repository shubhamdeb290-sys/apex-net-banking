import streamlit as st
import pandas as pd
import random
from datetime import datetime

# --- PAGE CONFIGURATION ---
st.set_page_config(page_title="Shubham-Bank Net Banking Portal", page_icon="🏦", layout="wide")

# --- SUPPORTED BANKS (Including Local Tripura & National Banks) ---
SUPPORTED_BANKS = [
    "State Bank of India (SBI)",
    "HDFC Bank",
    "Tripura Gramin Bank (TGB)",
    "Punjab National Bank (PNB)",
    "ICICI Bank",
    "Axis Bank",
    "Bank of Baroda (BoB)",
    "UCO Bank"
]

# --- INITIALIZE SESSION STATE (In-Memory Database) ---
if "users" not in st.session_state:
    # Pre-loaded demo accounts so you can test multi-bank transfers immediately
    st.session_state.users = {
        "rahul123": {
            "password": "pass",
            "full_name": "Rahul Debbarma",
            "bank": "Tripura Gramin Bank (TGB)",
            "account_no": "TGB80912345",
            "ifsc": "PUNB0RRBTGB",
            "balance": 25000.00,
            "transactions": [
                {
                    "Date & Time": "2026-12-01 10:30:00",
                    "Type": "Deposit",
                    "Details": "Initial Account Opening Deposit",
                    "Amount (₹)": "+25000.00",
                    "Balance (₹)": 25000.00
                }
            ]
        },
        "priya456": {
            "password": "pass",
            "full_name": "Priya Sharma",
            "bank": "State Bank of India (SBI)",
            "account_no": "SBI30987654",
            "ifsc": "SBIN0000002",
            "balance": 50000.00,
            "transactions": [
                {
                    "Date & Time": "2026-12-01 11:15:00",
                    "Type": "Deposit",
                    "Details": "Initial Account Opening Deposit",
                    "Amount (₹)": "+50000.00",
                    "Balance (₹)": 50000.00
                }
            ]
        }
    }

if "logged_in_user" not in st.session_state:
    st.session_state.logged_in_user = None


# --- HELPER FUNCTIONS ---
def generate_account_number(bank_name):
    prefix = "".join([word[0] for word in bank_name.split() if word[0].isupper()])[:3]
    digits = random.randint(10000000, 99999999)
    return f"{prefix}{digits}"


def generate_ifsc(bank_name):
    if "SBI" in bank_name:
        return f"SBIN000{random.randint(1000, 9999)}"
    elif "HDFC" in bank_name:
        return f"HDFC000{random.randint(1000, 9999)}"
    elif "Tripura" in bank_name:
        return f"PUNB0RRBTGB"
    elif "Punjab" in bank_name:
        return f"PUNB0{random.randint(100000, 999999)}"
    else:
        return f"BANK000{random.randint(1000, 9999)}"


def record_transaction(username, tx_type, details, amount_str, new_balance):
    st.session_state.users[username]["transactions"].insert(0, {
        "Date & Time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "Type": tx_type,
        "Details": details,
        "Amount (₹)": amount_str,
        "Balance (₹)": round(new_balance, 2)
    })


# --- AUTHENTICATION VIEWS (LOGIN & CREATE ACCOUNT) ---
def auth_page():
    st.title("🏦 Shubham Bank Net Banking Portal")
    st.markdown("Access **SBI, HDFC, Tripura Gramin Bank, PNB**, and more from one secure dashboard.")

    tab1, tab2 = st.tabs(["🔐 Login to Account", "📝 Open New Bank Account"])

    # --- LOGIN TAB ---
    with tab1:
        st.subheader("Customer Login")
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Login", use_container_width=True)

            if submitted:
                users = st.session_state.users
                if username in users and users[username]["password"] == password:
                    st.session_state.logged_in_user = username
                    st.success("Login successful! Redirecting...")
                    st.rerun()
                else:
                    st.error("Invalid username or password.")

        with st.expander("💡 Demo Credentials (Click to view)"):
            st.write("**User 1 (Tripura Gramin Bank):** Username: `rahul123` | Password: `pass` | Acc: `TGB80912345`")
            st.write("**User 2 (SBI):** Username: `priya456` | Password: `pass` | Acc: `SBI30987654`")

    # --- CREATE ACCOUNT TAB ---
    with tab2:
        st.subheader("Create New Bank Account")
        with st.form("register_form"):
            col1, col2 = st.columns(2)
            with col1:
                full_name = st.text_input("Full Name (as per Aadhaar/PAN)")
                selected_bank = st.selectbox("Select Bank", SUPPORTED_BANKS)
                initial_deposit = st.number_input("Initial Deposit Amount (₹)", min_value=500.0, value=1000.0, step=500.0)
            with col2:
                new_username = st.text_input("Choose Username")
                new_password = st.text_input("Create Password", type="password")
                confirm_password = st.text_input("Confirm Password", type="password")

            reg_submitted = st.form_submit_button("Create Account", use_container_width=True)

            if reg_submitted:
                if not full_name or not new_username or not new_password:
                    st.warning("Please fill in all fields.")
                elif new_username in st.session_state.users:
                    st.error("Username already exists. Please choose another.")
                elif new_password != confirm_password:
                    st.error("Passwords do not match.")
                else:
                    acc_no = generate_account_number(selected_bank)
                    ifsc = generate_ifsc(selected_bank)
                    st.session_state.users[new_username] = {
                        "password": new_password,
                        "full_name": full_name,
                        "bank": selected_bank,
                        "account_no": acc_no,
                        "ifsc": ifsc,
                        "balance": float(initial_deposit),
                        "transactions": [
                            {
                                "Date & Time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                                "Type": "Deposit",
                                "Details": "Initial Account Opening Deposit",
                                "Amount (₹)": f"+{initial_deposit:.2f}",
                                "Balance (₹)": float(initial_deposit)
                            }
                        ]
                    }
                    st.success(f"Account created successfully with **{selected_bank}**!")
                    st.info(f"**Account Number:** `{acc_no}` | **IFSC:** `{ifsc}` — You can now log in.")


# --- MAIN BANKING DASHBOARD ---
def banking_dashboard():
    username = st.session_state.logged_in_user
    user_data = st.session_state.users[username]

    # --- SIDEBAR ---
    with st.sidebar:
        st.header(f"🏛️ {user_data['bank']}")
        st.write(f"**Welcome,** {user_data['full_name']}")
        st.divider()
        st.write(f"**Account No:** `{user_data['account_no']}`")
        st.write(f"**IFSC Code:** `{user_data['ifsc']}`")
        st.metric(label="Available Balance", value=f"₹ {user_data['balance']:,.2f}")
        st.divider()

        menu = st.radio(
            "Banking Services",
            ["📊 Account Overview & Statement", "💸 Fund Transfer (IMPS/NEFT)", "💰 Deposit & Withdraw"]
        )

        st.divider()
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.logged_in_user = None
            st.rerun()

    # --- MAIN CONTENT AREA ---
    st.title(f"{user_data['bank']} - Net Banking")

    # 1. ACCOUNT OVERVIEW & BANK STATEMENT
    if menu == "📊 Account Overview & Statement":
        c1, c2, c3 = st.columns(3)
        c1.metric("Current Balance", f"₹ {user_data['balance']:,.2f}")
        c2.metric("Account Number", user_data['account_no'])
        c3.metric("Total Transactions", len(user_data['transactions']))

        st.subheader("📄 Bank Statement (Mini & Detailed)")
        df = pd.DataFrame(user_data["transactions"])
        st.dataframe(df, use_container_width=True, hide_index=True)

        # Download Statement as CSV
        csv = df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="📥 Download Bank Statement (CSV)",
            data=csv,
            file_name=f"{user_data['account_no']}_statement.csv",
            mime="text/csv"
        )

    # 2. FUND TRANSFER (INTRA-BANK & INTER-BANK)
    elif menu == "💸 Fund Transfer (IMPS/NEFT)":
        st.subheader("Transfer Funds to Any Bank Account")
        st.caption("Supports instant transfer to other portal users or external bank accounts.")

        with st.form("transfer_form"):
            col1, col2 = st.columns(2)
            with col1:
                beneficiary_bank = st.selectbox("Beneficiary Bank", SUPPORTED_BANKS)
                beneficiary_acc = st.text_input("Beneficiary Account Number (e.g., SBI30987654)")
                beneficiary_ifsc = st.text_input("Beneficiary IFSC Code (e.g., SBIN0000002)")
            with col2:
                beneficiary_name = st.text_input("Beneficiary Name")
                transfer_mode = st.selectbox("Transfer Mode", ["IMPS (Instant)", "NEFT", "RTGS"])
                amount = st.number_input("Amount to Transfer (₹)", min_value=1.0, step=100.0)

            remarks = st.text_input("Remarks (Optional)", placeholder="e.g., Rent, Family Support")
            transfer_btn = st.form_submit_button("Send Money Now", use_container_width=True)

            if transfer_btn:
                if not beneficiary_acc or not beneficiary_name or not beneficiary_ifsc:
                    st.warning("Please fill in all beneficiary details.")
                elif beneficiary_acc == user_data["account_no"]:
                    st.error("You cannot transfer funds to your own account.")
