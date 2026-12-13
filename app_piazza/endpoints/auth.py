
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
import models
from database import get_db
import schemas
from security import hash_password

router = APIRouter()

@router.post("/register", response_model=schemas.UserResponse, status_code=201)
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):

    existing_user = db.query(models.User).filter(models.User.email == user.email).first()

    if existing_user is not None:
        raise HTTPException(status_code=409, detail="Email already registered")

    db_user = models.User(
            user_name=user.username,
            email=user.email,
            password_hash=hash_password(user.password) # function created in security.py
        )

    db.add(db_user)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Email already registered")
    
    db.refresh(db_user)
    return db_user


    







@router.post("/login")