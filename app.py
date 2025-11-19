
import streamlit as st
import pandas as pd
from datetime import datetime, time

# --- File Setup ---
STAFF_FILE = 'staff.csv'
CLIENTS_FILE = 'clients.csv'
SHIFTS_FILE = 'shifts.csv'

def initialize_csv(file_path, columns):
    """Creates a CSV file with specified columns if it doesn't exist."""
    try:
        pd.read_csv(file_path)
    except FileNotFoundError:
        df = pd.DataFrame(columns=columns)
        df.to_csv(file_path, index=False)

initialize_csv(STAFF_FILE, ['Name'])
initialize_csv(CLIENTS_FILE, ['Client'])
initialize_csv(SHIFTS_FILE, ['Date', 'Time', 'Staff', 'Client'])

# --- Helper Functions ---
def load_data(file_path):
    """Loads data from a CSV file."""
    return pd.read_csv(file_path)

def save_data(file_path, df):
    """Saves a DataFrame to a CSV file."""
    df.to_csv(file_path, index=False)

# --- Page Functions ---
def view_rota():
    """Displays the weekly rota."""
    st.header("🗓️ View Rota")
    shifts_df = load_data(SHIFTS_FILE)

    if shifts_df.empty:
        st.warning("No shifts scheduled. Please add a shift.")
        return

    shifts_df['Date'] = pd.to_datetime(shifts_df['Date']).dt.date

    today = datetime.today().date()
    start_date = st.date_input("Select start date", today)
    end_date = st.date_input("Select end date", today)

    if start_date > end_date:
        st.error("Error: Start date must be before end date.")
        return

    mask = (shifts_df['Date'] >= start_date) & (shifts_df['Date'] <= end_date)
    filtered_df = shifts_df.loc[mask]

    if filtered_df.empty:
        st.info("No shifts found for the selected date range.")
    else:
        st.dataframe(filtered_df.sort_values(by=['Date', 'Time']).reset_index(drop=True))

def add_shift():
    """Form to add a new shift."""
    st.header("➕ Add a New Shift")

    staff_df = load_data(STAFF_FILE)
    clients_df = load_data(CLIENTS_FILE)

    if staff_df.empty or clients_df.empty:
        st.warning("Please add staff and clients before adding a shift.")
        return

    with st.form("add_shift_form"):
        date = st.date_input("Date")
        time_val = st.time_input("Time", time(9, 0))
        staff_member = st.selectbox("Staff Member", staff_df['Name'].tolist())
        client = st.selectbox("Client", clients_df['Client'].tolist())
        submitted = st.form_submit_button("Add Shift")

        if submitted:
            new_shift = pd.DataFrame({
                'Date': [date],
                'Time': [time_val.strftime("%H:%M")],
                'Staff': [staff_member],
                'Client': [client]
            })
            shifts_df = load_data(SHIFTS_FILE)
            updated_shifts = pd.concat([shifts_df, new_shift], ignore_index=True)
            save_data(SHIFTS_FILE, updated_shifts)
            st.success(f"Shift added for {staff_member} with {client} on {date} at {time_val.strftime('%H:%M')}.")

def manage_staff():
    """Page to add and view staff."""
    st.header("👩‍⚕️ Manage Staff")
    staff_df = load_data(STAFF_FILE)

    st.subheader("Current Staff")
    if staff_df.empty:
        st.info("No staff members found.")
    else:
        st.dataframe(staff_df)

    with st.form("add_staff_form"):
        new_staff_name = st.text_input("Add New Staff Member")
        submitted = st.form_submit_button("Add Staff")

        if submitted and new_staff_name:
            if new_staff_name not in staff_df['Name'].tolist():
                new_staff = pd.DataFrame({'Name': [new_staff_name]})
                updated_staff = pd.concat([staff_df, new_staff], ignore_index=True)
                save_data(STAFF_FILE, updated_staff)
                st.success(f"{new_staff_name} has been added to the staff list.")
                st.rerun()
            else:
                st.error(f"{new_staff_name} already exists in the staff list.")

def manage_clients():
    """Page to add and view clients."""
    st.header("🏠 Manage Clients")
    clients_df = load_data(CLIENTS_FILE)

    st.subheader("Current Clients")
    if clients_df.empty:
        st.info("No clients found.")
    else:
        st.dataframe(clients_df)

    with st.form("add_client_form"):
        new_client_name = st.text_input("Add New Client")
        submitted = st.form_submit_button("Add Client")

        if submitted and new_client_name:
            if new_client_name not in clients_df['Client'].tolist():
                new_client = pd.DataFrame({'Client': [new_client_name]})
                updated_clients = pd.concat([clients_df, new_client], ignore_index=True)
                save_data(CLIENTS_FILE, updated_clients)
                st.success(f"{new_client_name} has been added to the client list.")
                st.rerun()
            else:
                st.error(f"{new_client_name} already exists in the client list.")


# --- Main App ---
st.title("Simple Care Rota App")

PAGES = {
    "View Rota": view_rota,
    "Add Shift": add_shift,
    "Manage Staff": manage_staff,
    "Manage Clients": manage_clients,
}

st.sidebar.title("Navigation")
selection = st.sidebar.radio("Go to", list(PAGES.keys()))
page = PAGES[selection]
page()
