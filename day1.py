import streamlit as st 
import time
st.title("ANANTHAM MANASA PATEL")
st.snow()
st.radio("choose an option",["option 1","option 2","option 3"])
st.number_input("enter a input",step=1)
st.markdown("#manasa#")
st.markdown("##manasa##")
st.markdown("###manasa###")
st.checkbox("check me out")
st.text_input("enter a long text")
st.radio("Choose an option",["option 1","option 2","option 3,"])
num=st.selectbox("select an option",["option A","option B","option c"])
st.write(f"You selected: {num}")
st.title("User Registration Form")

with st.form("my_form"):
    name = st.text_input("Enter your name")
    age = st.number_input("Enter your age", min_value=1, max_value=100)
    gender = st.selectbox("Select Gender", ["Male", "Female", "Other"])
    
    submit = st.form_submit_button("Submit")

if submit:
    st.write("Name:", name)
    st.write("Age:", age)
    st.write("Gender:", gender)
st.markdown("___")

    