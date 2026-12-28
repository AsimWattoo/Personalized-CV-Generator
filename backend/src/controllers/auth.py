from fastapi import HTTPException, Response
from src.dtos import RegisterDTO, LoginDTO
from src.models import User
from src.services import PasswordHasher, TokenManager
from sqlalchemy.exc import IntegrityError
from src.dependencies import UserRepoDep

def register(body: RegisterDTO, user_repo: UserRepoDep):

    existing_user_with_email = user_repo.get_by_email(body.email)

    if existing_user_with_email:
        raise HTTPException(status_code=400, detail="A user with the same email already exists")
    
    existing_user_with_username = user_repo.get_by_username(body.username)

    if existing_user_with_username:
        raise HTTPException(status_code=400, detail="A user with the same username already exists")     

    hash = PasswordHasher.hash(body.password)

    new_user_data = {
        "first_name": body.first_name,
        "last_name": body.last_name,
        "username": body.username,
        "email": body.email,
        "password_hash": hash
    }

    new_user = user_repo.create_user(new_user_data)

    return {
        'id': new_user.id,
        "email": new_user.email,
        'username': new_user.username,
        "message": "User registered successfully"
    }\

async def login(response: Response, body: LoginDTO, tokenManager: TokenManager, user_repo: UserRepoDep):

    user: User | None = None

    # If the usernamme or email field contains an @ symbol
    if "@" in body.username_or_email:
        user = user_repo.get_by_email(body.username_or_email)
    else:
        user = user_repo.get_by_username(body.username_or_email)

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
