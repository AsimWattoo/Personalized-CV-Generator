from fastapi import HTTPException
from src.dtos import RegisterDTO
from sqlalchemy.orm import Session
from src.models import User
from src.services import PasswordHasher
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

def register_user(body: RegisterDTO, db: Session):

    email_query = (
        select(User)
        .where(User.email == body.email)
    )
    existing_user_with_email = db.scalar(email_query)

    if existing_user_with_email:
        raise HTTPException(status_code=400, detail="A user with the same email already exists")
    
    username_query = (
        select(User)
        .where(User.username == body.username)
    )

    existing_user_with_username = db.scalar(username_query)

    if existing_user_with_username:
        raise HTTPException(status_code=400, detail="A user with the same username already exists")     

    hash = PasswordHasher.hash(body.password)

    new_user = User(
        first_name = body.first_name,
        last_name = body.last_name,
        username = body.username,
        email = body.email,
        password_hash = hash
    )

    db.add(new_user)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="An unexpected error occurs")

    db.refresh(new_user)

    return {
        'id': new_user.id,
        "email": new_user.email,
        'username': new_user.username,
        "message": "User registered successfully"
    }
