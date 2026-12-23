from pydantic import BaseModel, ConfigDict, EmailStr, Field, AwareDatetime, StringConstraints
from datetime import datetime
from typing import Literal, Annotated


# POST register endpoint
class UserRegister(BaseModel):
    user_name:str = None
    email:EmailStr
    password:str = Field(min_length=12)

class UserRegister_Response(BaseModel):
    user_id:int
    user_name:str | None
    email:EmailStr
    model_config = ConfigDict(from_attributes=True)


# POST login endpoint

class UserLogin(BaseModel):
    email:EmailStr
    password:str

class UserLogin_Response(BaseModel): # User Login returns a token which is validated for datatypes.
    access_token:str
    token_type:str

# Valid Group of Topic Names for URL:
Valid_Topics = Literal["Health", "Politics", "Sport", "Tech"]

Valid_Status = Literal["Live", "Expired"]

Valid_Non_Whitespace_String_Type = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]

# POST post
class PostCreate(BaseModel):
    title: Valid_Non_Whitespace_String_Type # existence of non_whitespace at least one character in title.
    body: Valid_Non_Whitespace_String_Type # existence of non_whitespace at least one character in body.
    topics:list[Valid_Topics] = Field(min_length=1) # Cannot have empty list
    expires_at:AwareDatetime # User is required to enter time that is aware of zone vs UTC time.

class PostCreate_Response(BaseModel):
    post_id: int #generated at db.flush()
    author_id: int
    title: str
    content: str
    creation_timestamp: datetime # this is UTC from our functions and in our database
    expiry_timestamp: datetime  # this is UTC from our functions and in our database   
    status: Valid_Status
    like_count: int
    dislike_count: int
    model_config = ConfigDict(from_attributes=True)

# POST comment
class CommentCreate(BaseModel):
    body:Valid_Non_Whitespace_String_Type

class CommentCreate_Response(BaseModel):
    comment_id: int
    post_id: int
    author_id: int
    content: str
    creation_timestamp: datetime

    model_config = ConfigDict(from_attributes=True)

# PUT reaction request
class ReactionCreate(BaseModel):
    value: Literal["like", "dislike"]

class ReactionCreate_Response(BaseModel):    
    like_count: int
    dislike_count: int

class PostRead_Response(BaseModel):
    post_id: int #generated at db.flush()
    author_id: int
    title: str
    content: str
    creation_timestamp: datetime # this is UTC from our functions and in our database
    expiry_timestamp: datetime  # this is UTC from our functions and in our database   
    status: Valid_Status
    like_count: int
    dislike_count: int
    topics:list[Valid_Topics]
    comments:list[CommentCreate_Response]
    model_config = ConfigDict(from_attributes=True)

# GET HEALTH
class HealthGet_Response(BaseModel):
    status: str

# Topic Schema
class Topic_Schema(BaseModel):
    post_id:int
    topic_name: Valid_Topics # The only 4 topics allowed in request for most-active post.
    model_config = ConfigDict(from_attributes=True)



