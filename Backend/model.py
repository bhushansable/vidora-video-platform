
from sqlalchemy import Column , Integer , String ,Float , ForeignKey , Text ,DateTime
from sqlalchemy.sql import func
from database_connection import Base

class User(Base):
    __tablename__ = "users"

    id =Column(Integer,primary_key=True,index=True)
    username = Column(String(50),unique=True,nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    password = Column(String(255), nullable=False)
    role = Column(String(20), default="user" ,nullable=False)


class Video(Base):
    __tablename__ = "videos"

    id = Column(Integer,primary_key=True,index=True)
    title = Column(String(200),nullable=False)
    description = Column(Text,nullable=False)
    storage_key = Column(String(500), nullable=False)
    thumbnail_key = Column(String(500), nullable=True)
    user_id = Column(Integer,ForeignKey("users.id"),nullable=False)
    created_at = Column(DateTime(timezone=True),server_default=func.now())

    