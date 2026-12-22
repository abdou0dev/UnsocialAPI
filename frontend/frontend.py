import streamlit as st
import requests
from config import API

LINE_SPLIT = "<hr style='margin: 1px 0;' />"

st.title(":red[UnsocialAPI]")
st.markdown("Find your way")

if 'user' not in st.session_state:
    st.session_state.user = None

if st.session_state.user is None:
    username = st.text_input("username")
    password = st.text_input("password", type="password")

    if st.button("Enter"):
        response = requests.post(f"{API}/login", json={"username": username, "password": password})
        if response.ok:
            st.session_state.user = response.json()['username']
            st.session_state.user_id = response.json()['id']
            st.rerun()
        else:
            st.error(response.text)

    st.subheader("Don't have an account?")

    if st.button("Sign Up"):
        st.switch_page("pages/signup.py")

    st.stop()

user = st.session_state.user
if st.session_state.user:
    st.write(f"Welcome :green[{user}]")

with st.form("new_post"):
    title = st.text_input("Title")
    caption = st.text_input("Caption")
    media = st.file_uploader("Image or video")
    submitted = st.form_submit_button("Post")

if submitted:
    username_id = st.session_state.user_id
    data = {
        "username_id": username_id,
        "title": title,
        "caption": caption,
    }

    files = {'file': (media.name, media.getvalue(), media.type)} if media else None

    post_response = requests.post(f"{API}/posts", data=data, files=files)
    if post_response.ok:
        st.success("Posted.")
    else:
        st.error(post_response.text)

posts = requests.get(f"{API}/posts")

if not posts.ok:
    st.subheader("No posts yet. Try posting something.")
else:
    posts = posts.json()
    
    for post in posts:
        with st.form(f"post_{post['id']}"):
            st.subheader(post['title'])
            author = post['author']['username']
            st.markdown(f"u/{author}")
            file = post['filename']
            if file:
                file_r = requests.get(f"{API}/media/{file}")
                if file_r.ok:
                    st.image(file_r.content)
            if post['caption']:
                st.write(post['caption'])

            liked = st.form_submit_button(f"Like ({post['like_count']})")

            comment_input = st.text_input("Type your comment")
            comment_btn = st.form_submit_button("Comment")

            if liked:
                requests.post(f"{API}/posts/{post['id']}/like", params={'username_id': st.session_state.user_id})
                st.rerun()

            if comment_btn and comment_input:
                r = requests.post(f"{API}/posts/{post['id']}/comments", json={'username_id': st.session_state.user_id, 'comment': comment_input})
                if r.ok:
                    st.write("Comment posted.")
                    st.rerun()
                else:
                    st.error(r.text)

            comments = requests.get(f"{API}/posts/{post['id']}/comments").json()
            st.subheader("Comments")
            st.markdown(LINE_SPLIT, unsafe_allow_html=True)
            if comments:
                for comment in comments:
                    comment_user = requests.get(f"{API}/users/by-id/{st.session_state.user_id}").json()
                    st.markdown(f"#### u/{comment_user['username']}")
                    st.write('  ', comment['comment'])
                    st.markdown(LINE_SPLIT, unsafe_allow_html=True)