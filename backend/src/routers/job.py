from src.dtos import CreateJobDTO, UpdateJobDTO
from src.models import User
from src.dependencies import JobRepoDep
from fastapi import APIRouter, Depends
from src.middlewares import authenticate_token
import src.controllers.job as job_controller

router = APIRouter(
    prefix="/jobs",
    tags=["Jobs"]
)

@router.get("/{id}")
def get(id: int, job_repo: JobRepoDep, user: User = Depends(authenticate_token)):
    return job_controller.get_job(id, user, job_repo)

@router.get("/")
def get_all(job_repo: JobRepoDep, user: User = Depends(authenticate_token), page: int = 1, page_size: int = 10):
    return job_controller.get_all_jobs(user, job_repo, page, page_size)

@router.post("/")
def create(dto: CreateJobDTO, job_repo: JobRepoDep, user: User = Depends(authenticate_token)):
    return job_controller.create(user, job_repo, dto)

@router.post("/{id}")
def update(id: int, dto: UpdateJobDTO, job_repo: JobRepoDep, user: User = Depends(authenticate_token)):
    return job_controller.update(id, user, job_repo, dto)

@router.delete("/{id}")
def delete(id: int, repo: JobRepoDep, user: User = Depends(authenticate_token)):
    return job_controller.delete(id, user, repo)