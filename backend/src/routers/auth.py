from dependencies import TokenManagerDep
from fastapi import APIRouter, Depends, Response
from src.dtos import RegisterDTO, LoginDTO
from src.controllers.auth import register, login
from src.database import get_db
from sqlalchemy.orm import Session

router = APIRouter(
    prefix="/auth",
    tags=["Auth"]
)

@router.post("/register", status_code=201)
def register(body: RegisterDTO, db: Session = Depends(get_db)):
    return register(body, db)


def login(body: LoginDTO, response: Response, token_manager: TokenManagerDep, db: Session = Depends(get_db)):
    return login(response, body, token_manager, db)