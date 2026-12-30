from fastapi import HTTPException, Response, Request
from src.dtos import RegisterDTO, LoginDTO
from src.models import User
from src.services import PasswordHasher, TokenManager, TokenGenerator
from src.dependencies import UserRepoDep

refresh_token_cookie_name = "refresh_token"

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

async def login(response: Response, body: LoginDTO, token_manager: TokenManager, user_repo: UserRepoDep):

    user: User | None = None

    # If the usernamme or email field contains an @ symbol
    if "@" in body.username_or_email:
        user = user_repo.get_by_email(body.username_or_email)
    else:
        user = user_repo.get_by_username(body.username_or_email)

    if not user or not PasswordHasher.compare(body.password, user.password_hash):
        raise HTTPException(status_code=404, detail="Invalid credentials")

    tokens = await token_manager.generate_new_tokens(user)

    response.set_cookie(
        key= refresh_token_cookie_name,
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

async def logout(response: Response, user: User, token_manager: TokenManager):
    response.delete_cookie(refresh_token_cookie_name)
    await token_manager.revoke_refresh_token(user.id)
    
    return {
        "status": "success",
        "message": "Logged out successfully"
    }

async def refresh_token(request: Request, token_manager: TokenManager, user_repo: UserRepoDep):
    refresh_token = request.cookies.get(refresh_token_cookie_name)

    if refresh_token is None:
        raise HTTPException(status_code=401, detail="Unauthorized access")

    # Extracting the payload
    payload = TokenGenerator.decode_token(refresh_token)

    user_id = payload.get("id", None)

    # Finding the user based on the payload
    if user_id is None:
        raise HTTPException(status_code=401, detail="Invalid refresh token")


    user = user_repo.get({ "id": user_id })

    if user is None:
        raise HTTPException(status_code=401, detail="Unauthorized access")

    # Generating new access token
    tokens = await token_manager.generate_new_tokens(user)

    return {
        "access_token": tokens.access_token,
        "user": {
            "id": user.id,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "email": user.email,
            "username": user.username
        }
    }