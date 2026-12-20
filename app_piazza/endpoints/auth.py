# adapted from week 4 lab
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
import models
from database import get_db
import schemas
from security import hash_password, verify_password, create_access_token

router = APIRouter()

@router.post("/register", response_model=schemas.UserRegister_Response, status_code=201)
def register(user: schemas.UserRegister, db: Session = Depends(get_db)):

    existing_user = db.query(models.User).filter(models.User.email == user.email).first()

    if existing_user is not None:
        raise HTTPException(status_code=409, detail="Email already registered")

    db_user = models.User(
            user_name=user.user_name,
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


@router.post("/login", response_model=schemas.UserLogin_Response, status_code = 200)
def login(user_login: schemas.UserLogin, db: Session = Depends(get_db)):

    user = db.query(models.User).filter(models.User.email == user_login.email).first()

    if user is None:
        raise HTTPException(status_code=401, detail="Invalid email or password")

    if not verify_password(user_login.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = create_access_token({"sub": user.email})

    return {"access_token":token, "token_type":"bearer"}
