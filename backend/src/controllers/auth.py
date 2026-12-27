from fastapi import HTTPException, Response
from src.dtos import RegisterDTO, LoginDTO
from sqlalchemy.orm import Session
from src.models import User
from src.services import PasswordHasher, TokenManager
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

def register(body: RegisterDTO, db: Session):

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
    }\

async def login(response: Response, body: LoginDTO, tokenManager: TokenManager, db: Session):

    user: User | None = None

    # If the usernamme or email field contains an @ symbol
    if "@" in body.username_or_email:
        user_for_email_query = (
            select(User)
            .where(User.email == body.username_or_email)
        )

        user = db.scalar(user_for_email_query)
    else:
        user_for_username_query = (
            select(User)
            .where(User.username == body.username_or_email)
        )

        user = db.scalar(user_for_username_query)

    if not user or not PasswordHasher.compare(body.password, user.password_hash):
        raise HTTPException(status_code=404, detail="Invalid credentials")

    tokens = await tokenManager.generate_new_tokens(user)

    response.set_cookie(
        key= "refresh_token",
        value= tokens.refresh_token,
        httponly= True,
        secure= False,
        samesite= "none"
    )

    return {
        "user": {
            "id": user.id,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "email": user.email,
            "username": user.username
        },
        "access_token": tokens.access_token
    }

def my_info(user: User):
    return {
        "first_name": user.first_name,
        "last_name": user.last_name,
        "email": user.email,
        "username": user.username,
        "id": user.id
    }

async def logout(response: Response, user: User, tokenManager: TokenManager):
    response.delete_cookie("refresh_token")
    await tokenManager.revoke_refresh_token(user.id)
    
    return {
        "status": "success",
        "message": "Logged out successfully"
    }
