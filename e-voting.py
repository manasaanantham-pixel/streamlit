# SMART E-VOTING SYSTEM (FULL PROJECT)
# Frontend: Streamlit
# Backend: Python (Flask-like logic inside Streamlit)
# Database: SQLite

import streamlit as st
import sqlite3

# ---------------- DATABASE SETUP ----------------
conn = sqlite3.connect('evoting.db', check_same_thread=False)
c = conn.cursor()

# Create tables
c.execute('''CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            password TEXT,
            voted INTEGER DEFAULT 0)''')

c.execute('''CREATE TABLE IF NOT EXISTS votes (
            candidate TEXT,
            count INTEGER)''')

# Insert candidates if not exist
c.execute("SELECT COUNT(*) FROM votes")
if c.fetchone()[0] == 0:
    candidates = ['Alice', 'Bob', 'Charlie']
    for cand in candidates:
        c.execute("INSERT INTO votes VALUES (?, ?)", (cand, 0))
    conn.commit()

# ---------------- FUNCTIONS ----------------
def register(username, password):
    c.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
    conn.commit()

def login(username, password):
    c.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
    return c.fetchone()

def vote(user_id, candidate):
    c.execute("SELECT voted FROM users WHERE id=?", (user_id,))
    if c.fetchone()[0] == 1:
        return False

    c.execute("UPDATE votes SET count = count + 1 WHERE candidate=?", (candidate,))
    c.execute("UPDATE users SET voted=1 WHERE id=?", (user_id,))
    conn.commit()
    return True

def get_results():
    c.execute("SELECT * FROM votes")
    return c.fetchall()

# ---------------- UI ----------------
st.title("🗳️ Smart E-Voting System")

menu = st.sidebar.selectbox("Menu", ["Login", "Register", "Vote", "Results"])

if menu == "Register":
    st.subheader("Register")
    user = st.text_input("Username")
    pwd = st.text_input("Password", type='password')
    if st.button("Register"):
        register(user, pwd)
        st.success("Registered Successfully!")

elif menu == "Login":
    st.subheader("Login")
    user = st.text_input("Username")
    pwd = st.text_input("Password", type='password')
    if st.button("Login"):
        result = login(user, pwd)
        if result:
            st.session_state['user'] = result
            st.success("Login Successful!")
        else:
            st.error("Invalid Credentials")

elif menu == "Vote":
    st.subheader("Cast Your Vote")
    if 'user' not in st.session_state:
        st.warning("Please login first")
    else:
        candidates = [row[0] for row in get_results()]
        choice = st.radio("Choose Candidate", candidates)
        if st.button("Vote"):
            success = vote(st.session_state['user'][0], choice)
            if success:
                st.success("Vote Cast Successfully!")
            else:
                st.error("You have already voted!")

elif menu == "Results":
    st.subheader("Results")
    results = get_results()
    for candidate, count in results:
        st.write(f"{candidate}: {count} votes")

# ---------------- END ----------------

# HOW TO RUN:
# 1. Install Streamlit -> pip install streamlit
# 2. Run -> streamlit run filename.py
# 3. Open browser -> http://localhost:8501
