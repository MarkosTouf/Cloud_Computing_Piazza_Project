from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from database import Base

class Post(Base):
    __tablename__ = "posts"
    post_id = Column(Integer, primary_key =True, index =True)
    author_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    title = Column(String, nullable=False)
    content = Column(String, nullable=False)
    creation_timestamp = Column(DateTime, nullable=False)
    expiry_timestamp = Column(DateTime, nullable=False)
    status = Column(String, nullable=False)
    like_count = Column(Integer, nullable=False)
    dislike_count = Column(Integer, nullable=False)
    
# Create a new table for comments to hold more than one comment for same post.

class Comment(Base):
    __tablename__ = "comments"
    comment_id = Column(Integer, primary_key =True, index =True)
    post_id = Column(Integer, ForeignKey("posts.post_id"), nullable=False)
    author_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    content = Column(String, nullable=False)
    creation_timestamp =  Column(DateTime, nullable=False)

class Topic(Base):
    __tablename__ = "topics"
    post_id = Column(Integer, ForeignKey("posts.post_id"), primary_key =True, nullable=False)
    topic_name = Column(String, primary_key =True, nullable=False)

class User(Base):
    __tablename__ = "users"
    user_id = Column(Integer, primary_key =True, index =True)
    user_name = Column(String, nullable=True)
    email = Column(String, unique=True, index=True, nullable=False) # Checks that email should be unique, otherwise integrity error
    password_hash = Column(String, nullable=False)

class Reaction(Base):
   __tablename__ = "reactions"
   value = Column(String, nullable=False)
   post_id = Column(Integer, ForeignKey("posts.post_id"), primary_key = True, nullable=False)
   user_id = Column(Integer, ForeignKey("users.user_id"), primary_key = True, nullable=False)
