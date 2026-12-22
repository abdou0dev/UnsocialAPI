# UnsocialAPI

A look alike social media API using FastAPI and Streamlit.

## Features
- FastAPI based.
- Streamlit for frontend.
- Sqlalchemy
- Uses sqlite database.
- Login/Signup.
- Password hashing.
- username validation (duplicates, min and max length)
- Post form on top of the page.
- Posting with title, caption and a photo/video file.
- Liking and commenting.

## Screenshots

### Login
![Login](assets/1.png)

### Signup
![Signup](assets/2.png)

### Post Form
![Post Form](assets/3.png)

### Posts View
![Posts View](assets/4.png)

## Requirements
- Local network.
- FastAPI with latest version.
- Streamlit with latest version.
- sqlalchemy
- Requests
- pwdlib[argon2]

## Usage
Run:

```bash

python3 main.py 
streamlit run frontend/frontend.py

```
In two seperate terminals using the same virtual environment.
