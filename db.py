from sqlalchemy import create_engine, String, ForeignKey, event, Table, Column
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm import relationship

class Base(DeclarativeBase):
    pass

likes_table = Table(
    "likes",
    Base.metadata,
    Column("user_id", ForeignKey('users.id'), primary_key=True),
    Column("post_id", ForeignKey('posts.id'), primary_key=True),
)

class User(Base):
    __tablename__ = 'users'

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(unique=True, index=True)
    hashed_password: Mapped[str]

    posts: Mapped[list['Post']] = relationship(back_populates='author', cascade="all, delete-orphan")

    liked_posts: Mapped[list["Post"]] = relationship(secondary=likes_table, back_populates='liked_by')

class Comment(Base):
    __tablename__ = 'comments'

    id: Mapped[int] = mapped_column(primary_key=True)
    username_id: Mapped[int] = mapped_column(ForeignKey('users.id'))
    posts_id: Mapped[int] = mapped_column(ForeignKey('posts.id'))
    comment: Mapped[str]

    post: Mapped['Post'] = relationship(back_populates="comments")

class Post(Base):
    __tablename__ = 'posts'

    id: Mapped[int] = mapped_column(primary_key=True)
    username_id: Mapped[int] = mapped_column(ForeignKey('users.id'))
    title: Mapped[str | None]
    caption: Mapped[str | None]
    filename: Mapped[str | None]

    author: Mapped['User'] = relationship(back_populates='posts')

    liked_by: Mapped[list['User']] = relationship(secondary=likes_table, back_populates='liked_posts')

    comments: Mapped[list['Comment']] = relationship(back_populates='post', cascade="all, delete-orphan")

    @property
    def like_count(self) -> int:
        return len(self.liked_by)

    @property
    def comment_count(self) -> int:
        return len(self.comments)

SQLALCHEMY_DATABASE_URL = "sqlite:///./index.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL)
Base.metadata.create_all(bind=engine)
local_session = sessionmaker(autoflush=False, bind=engine)

@event.listens_for(engine, "connect")
def enable_fk(dbapi_conn, _):
    dbapi_conn.execute("PRAGMA foreign_keys=ON")

def get_db():
    db = local_session()
    try:
        yield db
    finally:
        db.close()