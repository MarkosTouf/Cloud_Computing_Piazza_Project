# adapted from week 4 lab

from datetime import datetime, timedelta, timezone
from pwdlib import PasswordHash
import jwt
import os
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from fastapi import Depends, HTTPException
from jwt.exceptions import InvalidTokenError
from sqlalchemy.orm import Session
from database import get_db

import models

password_context = PasswordHash.recommended()
bearer_scheme = HTTPBearer(auto_error=False)

ALGORITHM = "HS256"
SECRET_KEY = os.environ["JWT_SECRET"]
ACCESS_TOKEN_EXPIRE_MINUTES = 30 #30 minutes to access token expiry

def hash_password(password:str) -> str:
    return password_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    # Check whether a plain password matches the stored hash.
    return password_context.verify(plain_password, hashed_password)

def create_access_token(data:dict):
    to_encode = data.copy()
    expiry_time = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expiry_time})
    return jwt.encode( to_encode, SECRET_KEY, algorithm=ALGORITHM )


def get_current_user(credentials: HTTPAuthorizationCredentials|None = Depends(bearer_scheme), db: Session = Depends(get_db)):

    if credentials is None: # missing token 
        raise HTTPException(status_code = 401, detail="Not Authenticated")

    token = credentials.credentials #Extracting the token
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM], options={"require": ["sub", "exp"]}) #decode token with same secret key and algorithm.
        user_email = payload.get("sub")
        if not isinstance(user_email, str) or not user_email: #is not empty string
            raise HTTPException(status_code=401, detail="Invalid token")
        
    except InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")    

    user = db.query(models.User).filter(models.User.email == user_email).first()
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")

    return user