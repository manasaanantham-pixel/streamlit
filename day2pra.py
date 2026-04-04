import streamlit as st 
import time

st.title("REGISTRATION FORM")

with st.form("my_form"):
    col1, col2 = st.columns(2)

    with col1:
        first_name = st.text_input("Enter first name")

    with col2:
        last_name = st.text_input("Enter second name")

    mail = st.text_input("Enter your mail")
    age = st.number_input("Enter your age", min_value=1, max_value=100)
    address = st.text_area("Enter your address")

    password = st.text_input("Enter password", type="password")
    confirm_password = st.text_input("Confirm password", type="password")

    submit = st.form_submit_button("Submit")
    
   

