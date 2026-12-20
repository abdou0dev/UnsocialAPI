from pydantic import BaseModel, Field, ConfigDict

class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=15)
    password: str = Field(min_length=8)

class UserLogin(BaseModel):
    username: str = Field(min_length=3, max_length=15)
    password: str = Field(min_length=8)

class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str

class PostOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username_id: int
    title: str | None
    caption: str | None
    filename: str | None
    like_count: int = 0
    comment_count: int = 0
    author: UserOut

class CommentCreate(BaseModel):
    username_id: int
    comment: str = Field(min_length=1)

class CommentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    username_id: int
    comment: str
