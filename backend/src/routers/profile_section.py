from src.dependencies import ProfileSectionRepoDep
from src.models import User, ProfileSectionType
from fastapi import APIRouter, Depends
from src.middlewares import authenticate_token
import src.controllers.profile_section as ProfileSectionController
from src.dtos import ProfileSectionCreateUpdateDTO

router = APIRouter(
    prefix="/profile-sections",
    tags=["Profile Section"]
)

@router.get("/")
def get(repo: ProfileSectionRepoDep, user: User = Depends(authenticate_token)):
    return ProfileSectionController.get_user_profile_sections(user.id, repo)

@router.post("/{type}")
def create_or_update(type: ProfileSectionType, repo: ProfileSectionRepoDep, dto: ProfileSectionCreateUpdateDTO, user: User = Depends(authenticate_token)):
    return ProfileSectionController.create_or_update_section(user.id, type, dto, repo)

@router.delete("/{id}")
def delete(id: int, repo: ProfileSectionRepoDep, user: User = Depends(authenticate_token)):
    return ProfileSectionController.delete_section(user.id, id, repo)
