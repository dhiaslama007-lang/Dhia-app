
import streamlit as st
import pandas as pd
import os

# Load the data
DATA_FILE = "mock_refund_requests.csv"

@st.cache_data
def load_data():
    if os.path.exists(DATA_FILE):
        return pd.read_csv(DATA_FILE)
    return pd.DataFrame(columns=[
        'Request_ID', 'Customer_Name', 'Refund_Type', 'Amount', 'Submitted_By',
        'Status', 'Finance_Validation', 'Manager_Approval',
        'CMT_Action', 'P2P_Confirmation'
    ])

df = load_data()

st.title("🔐 Role-Based Refund Request Dashboard")

# Sidebar: Role selection
st.sidebar.header("👤 Select Your Role")
role = st.sidebar.selectbox("Role", ["Agent", "Finance", "Manager", "CMT", "P2P"])

# Filter based on role
if role == "Agent":
    st.header("📤 Submit New Refund Request")

    with st.form("new_request"):
        customer_name = st.text_input("Customer Name")
        refund_type = st.selectbox("Refund Type", ["Excess Payment", "Device Return"])
        amount = st.number_input("Amount", min_value=0.0)
        submitted_by = st.text_input("Submitted By (Agent Name)")
        pos_file = st.file_uploader("Upload POS Screenshot", type=["png", "jpg", "jpeg", "pdf"])
        excel_file = st.file_uploader("Upload Refund Excel Sheet", type=["xlsx", "xls"])

        submit_btn = st.form_submit_button("Submit Request")

        if submit_btn:
            new_id = df['Request_ID'].max() + 1 if not df.empty else 1001
            new_row = {
                'Request_ID': new_id,
                'Customer_Name': customer_name,
                'Refund_Type': refund_type,
                'Amount': amount,
                'Submitted_By': submitted_by,
                'Status': 'Submitted',
                'Finance_Validation': 'Pending',
                'Manager_Approval': 'Pending',
                'CMT_Action': 'Pending',
                'P2P_Confirmation': 'Pending'
            }
            df = df.append(new_row, ignore_index=True)
            df.to_csv(DATA_FILE, index=False)
            st.success(f"Request #{new_id} submitted successfully!")

elif role == "Finance":
    st.header("✅ Finance Validation")
    for idx, row in df[df['Finance_Validation'] == "Pending"].iterrows():
        with st.expander(f"Request #{row['Request_ID']} - {row['Customer_Name']}"):
            st.write(row)
            decision = st.radio(f"Validate Payment?", ["Pending", "Validated", "Rejected"], index=0, key=f"finance_{idx}")
            if st.button("Update", key=f"finance_btn_{idx}"):
                df.at[idx, 'Finance_Validation'] = decision
                if decision == "Validated":
                    df.at[idx, 'Status'] = "Validated by Finance"
                elif decision == "Rejected":
                    df.at[idx, 'Status'] = "Submitted"
                df.to_csv(DATA_FILE, index=False)
                st.success("Status updated.")

elif role == "Manager":
    st.header("🧾 Manager Approval")
    for idx, row in df[(df['Finance_Validation'] == "Validated") & (df['Manager_Approval'] == "Pending")].iterrows():
        with st.expander(f"Request #{row['Request_ID']}"):
            st.write(row)
            decision = st.radio("Manager Decision", ["Pending", "Approved", "Rejected"], index=0, key=f"mgr_{idx}")
            if st.button("Approve/Reject", key=f"mgr_btn_{idx}"):
                df.at[idx, 'Manager_Approval'] = decision
                if decision == "Approved":
                    df.at[idx, 'Status'] = "Approved by Manager"
                elif decision == "Rejected":
                    df.at[idx, 'Status'] = "Submitted"
                df.to_csv(DATA_FILE, index=False)
                st.success("Approval status updated.")

elif role == "CMT":
    st.header("🔄 Reverse Excess Payment (CMT)")
    for idx, row in df[(df['Manager_Approval'] == "Approved") & (df['CMT_Action'] == "Pending")].iterrows():
        with st.expander(f"Request #{row['Request_ID']}"):
            st.write(row)
            decision = st.radio("Reverse Payment?", ["Pending", "Reversed"], index=0, key=f"cmt_{idx}")
            if st.button("Confirm Reversal", key=f"cmt_btn_{idx}"):
                df.at[idx, 'CMT_Action'] = decision
                if decision == "Reversed":
                    df.at[idx, 'Status'] = "Reversed by CMT"
                df.to_csv(DATA_FILE, index=False)
                st.success("CMT action recorded.")

elif role == "P2P":
    st.header("💸 Final Refund by P2P Team")
    for idx, row in df[(df['CMT_Action'] == "Reversed") & (df['P2P_Confirmation'] == "Pending")].iterrows():
        with st.expander(f"Request #{row['Request_ID']}"):
            st.write(row)
            confirm = st.radio("Confirm Refund?", ["Pending", "Paid"], index=0, key=f"p2p_{idx}")
            if st.button("Confirm Payment", key=f"p2p_btn_{idx}"):
                df.at[idx, 'P2P_Confirmation'] = confirm
                if confirm == "Paid":
                    df.at[idx, 'Status'] = "Paid"
                df.to_csv(DATA_FILE, index=False)
                st.success("P2P refund confirmed.")

st.markdown("---")
st.subheader("📋 All Requests")
st.dataframe(df, use_container_width=True)
