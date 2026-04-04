import requests 
import streamlit as st 
 
city = st.text_input("enter city")
API_KEY = "126ebc4195c16d8217760a921483e043"
if city:
     url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}"
     response = requests.get(url)
     data = response.json()
     
     st.write(data)
     