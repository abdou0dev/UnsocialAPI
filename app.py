from fastapi import FastAPI, Depends, HTTPException, Form, UploadFile, File
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from db import User, Post, Comment, get_db
from schemas import UserCreate, UserOut, PostOut, UserLogin, CommentCreate, CommentOut

from sqlalchemy.exc import IntegrityError
from sqlalchemy import select

from pwdlib import PasswordHash

import uuid

app = FastAPI() # Initializing FastAPI instance.

MEDIA_DIR = Path(__file__).parent / "media"
MEDIA_DIR.mkdir(exist_ok=True)

password_hasher = PasswordHash.recommended()

app.mount("/media", StaticFiles(directory=MEDIA_DIR), name='media') # Mounting /media directory for files streaming.

# Login
@app.post("/login", response_model=UserOut)
def login(data: UserLogin, db=Depends(get_db)):
    user = db.scalar(select(User).where(User.username == data.username))
    if not user:
        raise HTTPException(404, "User not found")

    if not password_hasher.verify(data.password, user.hashed_password):
        raise HTTPException(401, "Username or password incorrect")
    return user

# User Create
@app.post("/create-user", response_model=UserOut)
def create_user(data: UserCreate, db=Depends(get_db)):
    # Checking if user already exists.
    check_users = db.scalar(select(User).where(User.username == data.username))
    if check_users:
        raise HTTPException(400, "Username is taken, try a different one")
    
    hashed = password_hasher.hash(data.password) # Hashing password
    user = User(username=data.username, hashed_password=hashed)
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
    db.refresh(user)
    return {"id": user.id, "username": user.username}

# Fetching user by id.
@app.get("/users/by-id/{user_id}", response_model=UserOut)
def get_user_by_id(user_id: int, db=Depends(get_db)):
    user = db.scalar(select(User).where(User.id == user_id))
    if not user:
        raise HTTPException(404, "User not found")
    return user

# Fetching all posts.
@app.get("/posts", response_model=list[PostOut])
def get_posts(limit: int | None = None, db=Depends(get_db)):
    posts = db.scalars(select(Post).order_by(Post.id).limit(limit)).all()
    if not posts :
        raise HTTPException(404, "Not posts yet")
    return posts

# Creating a post.
@app.post("/posts", response_model=PostOut)
async def create_post(
    username_id: int = Form(...),
    title: str | None = Form(...),
    caption: str | None = Form(None),
    file: UploadFile | None = File(None),
    db=Depends(get_db)
):
    filename = None
    if file and file.filename:
        ext = Path(file.filename).suffix.lower()
        filename = f"{uuid.uuid4().hex}{ext}"
        (MEDIA_DIR / filename).write_bytes(await file.read())

    post = Post(
        username_id = username_id,
        title = title,
        caption = caption,
        filename = filename
        )

    db.add(post)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(500, "Could not save post")
    db.refresh(post)
    return post

# Liking / Unliking a post.
@app.post("/posts/{post_id}/like")
def toggle_like(post_id: int, username_id: int, db=Depends(get_db)):
    post = db.get(Post, post_id)
    user = db.get(User, username_id)
    if post is None or user is None:
        raise HTTPException(404, "Post or user not found")

    if user in post.liked_by:
        post.liked_by.remove(user)
        liked = False
    else:
        post.liked_by.append(user)
        liked = True
    db.commit()

    return {"liked": liked, "likes": len(post.liked_by)}

# Add comment.
@app.post("/posts/{post_id}/comments", response_model= CommentOut)
def add_comment(post_id: int, data: CommentCreate, db=Depends(get_db)):
    if not db.get(Post, post_id):
        raise HTTPException(404, "Post not found")
    if not db.get(User, data.username_id):
        raise HTTPException(404, "User not found")

    comment = Comment(username_id=data.username_id, posts_id=post_id, comment=data.comment)
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment

# Fetching comments.
@app.get("/posts/{post_id}/comments", response_model=list[CommentOut])
def list_comments(post_id: int, db=Depends(get_db)):
    return db.scalars(select(Comment).where(Comment.posts_id == post_id).order_by(Comment.id)).all()