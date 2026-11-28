import streamlit as st

st.set_page_config(page_title="Student Mode")

st.title("Student Mode")
st.caption("A student allowance budgeting prototype.")

st.header("Welcome to Student Mode! Input your monthly allowance.")

with st.form("allowance_form"):
    allowance = st.number_input("Enter your monthly allowance: ", 
                min_value=0, 
                step=1, 
                key="allowance", 
                placeholder="Enter your allowance here")
    days = st.number_input(
                "How many days should this allowance last?",
                min_value=1,
                step=1,
                key="days",
                placeholder="For example: 31",
                )

    submitted = st.form_submit_button("Submit") 
daily_allowance = allowance / days if days > 0 else 0

if submitted:
    st.success(f"Your monthly allowance is: ₦{allowance:,.2f}")
    st.info(f"This allowance will last for {days} days.")
    st.info(f"Your daily allowance is: ₦{daily_allowance:,.2f}")