from fastapi import Depends
from src.database import get_db
from src.repos import UserRepo, ProfileSectionRepo
from sqlalchemy.orm import Session
from typing import Annotated

def get_user_repo(db: Session = Depends(get_db)):
    return UserRepo(db)

def get_profile_section_repo(db: Session = Depends(get_db)):
    return ProfileSectionRepo(db)

UserRepoDep = Annotated[UserRepo, Depends(get_user_repo)]
ProfileSectionRepoDep = Annotated[ProfileSectionRepo, Depends(get_profile_section_repo)]