from src.middlewares import authenticate_token
from src.models import User
from src.dependencies import TokenManagerDep, UserRepoDep
from fastapi import APIRouter, Depends, Response, Request
from src.dtos import RegisterDTO, LoginDTO
import src.controllers.auth as auth_controller

router = APIRouter(
    prefix="/auth",
    tags=["Auth"]
)

@router.post("/register", status_code=201)
def register(body: RegisterDTO, user_repo: UserRepoDep):
    return auth_controller.register(body, user_repo)

@router.post("/login", status_code=200)
async def login(body: LoginDTO, response: Response, token_manager: TokenManagerDep, user_repo: UserRepoDep):
    return await auth_controller.login(response, body, token_manager, user_repo)

@router.get("/my-info")
def my_info(user: User = Depends(authenticate_token)):
    return auth_controller.my_info(user)

@router.post("/logout")
async def logout(response: Response, token_manager: TokenManagerDep, user: User = Depends(authenticate_token)):
    return await auth_controller.logout(response, user, token_manager)

@router.post("/refresh/token")
async def refresh_token(request: Request, token_manager: TokenManagerDep, user_repo: UserRepoDep):
    return await auth_controller.refresh_token(request, token_manager, user_repo)