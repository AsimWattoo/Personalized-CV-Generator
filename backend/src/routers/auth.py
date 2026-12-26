from fastapi import APIRouter, Depends
from src.dtos import RegisterDTO
from src.controllers.auth import register_user
from src.database import get_db
from sqlalchemy.orm import Session

router = APIRouter(
    prefix="/auth",
    tags=["Auth"]
)

@router.post("/register", status_code=201)
def register(body: RegisterDTO, db: Session = Depends(get_db)):
    return register_user(body, db)