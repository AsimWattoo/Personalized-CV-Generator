from src.middlewares import authenticate_token
from src.models import User
from src.dependencies import TokenManagerDep
from fastapi import APIRouter, Depends, Response
from src.dtos import RegisterDTO, LoginDTO
import src.controllers.auth as auth_controller
from src.database import get_db
from sqlalchemy.orm import Session

router = APIRouter(
    prefix="/auth",
    tags=["Auth"]
)

@router.post("/register", status_code=201)
def register(body: RegisterDTO, db: Session = Depends(get_db)):
    return auth_controller.register(body, db)

@router.post("/login", status_code=200)
async def login(body: LoginDTO, response: Response, token_manager: TokenManagerDep, db: Session = Depends(get_db)):
    return await auth_controller.login(response, body, token_manager, db)

@router.get("/my-info")
def my_info(user: User = Depends(authenticate_token)):
    return auth_controller.my_info(user)

@router.post("/logout")
async def logout(response: Response, tokenManager: TokenManagerDep, user: User = Depends(authenticate_token)):
    return await auth_controller.logout(response, user, tokenManager)