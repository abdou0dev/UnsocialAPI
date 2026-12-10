import streamlit as st
import requests
from config import API

st.title("Sign up to :red[UnsocialAPI]")

username = st.text_input("Set your username")
password = st.text_input("Set a password", type="password")

if st.button("Sign Up"):

    if len(password) < 8:
        st.error("Password length must be 8 or greater.")
        st.rerun()
    response = requests.post(f"{API}/create-user", json={"username": username, "password": password})
    if response.ok:
        st.success("You have signed up. Redirecting you to the main page...")
        st.switch_page("frontend.py")

    else:
        st.error(response.text)
