from fastapi import Depends
from src.database import get_db
from src.repos import UserRepo
from sqlalchemy.orm import Session
from typing import Annotated

def get_user_repo(db: Session = Depends(get_db)):
    return UserRepo(db)

UserRepoDep = Annotated[UserRepo, Depends(get_user_repo)]