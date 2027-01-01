from fastapi import Depends
from src.database import get_db
from src.repos import UserRepo, ProfileSectionRepo, JobRepo, ResumeRepo, ResumeSectionRepo
from sqlalchemy.orm import Session
from typing import Annotated

def get_user_repo(db: Session = Depends(get_db)):
    return UserRepo(db)

def get_profile_section_repo(db: Session = Depends(get_db)):
    return ProfileSectionRepo(db)

def get_job_repo(db: Session = Depends(get_db)):
    return JobRepo(db)

def get_resume_repo(job_repo: JobRepoDep, db: Session = Depends(get_db)):
    return ResumeRepo(db, job_repo)

def get_resume_section_repo(resume_repo: ResumeRepoDep, db: Session = Depends(get_db)):
    return ResumeSectionRepo(db, resume_repo)

UserRepoDep = Annotated[UserRepo, Depends(get_user_repo)]
ProfileSectionRepoDep = Annotated[ProfileSectionRepo, Depends(get_profile_section_repo)]
JobRepoDep = Annotated[JobRepo, Depends(get_job_repo)]
ResumeRepoDep = Annotated[ResumeRepo, Depends(get_resume_repo)]
ResumeSectionRepoDep = Annotated[ResumeSectionRepo, Depends(get_resume_section_repo)]