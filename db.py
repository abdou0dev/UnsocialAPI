from sqlalchemy import create_engine, String, ForeignKey, event
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column
from sqlalchemy.orm import sessionmaker

class Base(DeclarativeBase):
    pass

class User(Base):
    __tablename__ = 'users'

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(unique=True, index=True)
    hashed_password: Mapped[str]

class Post(Base):
    __tablename__ = 'posts'

    id: Mapped[int] = mapped_column(primary_key=True)
    username_id: Mapped[int] = mapped_column(ForeignKey('users.id'))
    title: Mapped[str | None]
    caption: Mapped[str | None]
    filename: Mapped[str | None]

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