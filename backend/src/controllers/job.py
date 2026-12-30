from fastapi import HTTPException
from src.dtos import CreateJobDTO, UpdateJobDTO
from src.models import User, Job
from src.dependencies import JobRepoDep

def get_job(id: int, user: User, job_repo: JobRepoDep):
    if not id:
        raise HTTPException(status_code=400, detail="Id is required")

    job = job_repo.get({
        "id": id,
        "user_id": user.id
    }, fields_to_fill=["resume"])

    return {
        "id": job.id,
        "title": job.title,
        "description": job.description,
        "company": job.company,
        "platform": job.platform,
        "resume": job.resume
    }

def get_all_jobs(user: User, job_repo: JobRepoDep, page: int = 1, page_size: int = 10):
    start = (page - 1) * page_size
    end = start + page_size
    return job_repo.get_all({ "user_id": user.id }, sort_by="id", offset=start, limit=end)

def create(user: User, job_repo: JobRepoDep, dto: CreateJobDTO):
    job = Job(
        title = dto.title,
        company = dto.company,
        platform = dto.platform,
        description = dto.description,
        user_id=user.id
    )

    created_job = job_repo.create(job)

    return {
        "id": created_job.id,
        "title": created_job.title,
        "company": created_job.company,
        "platform": created_job.platform,
        "description": created_job.description
    }

def update(id: int, user: User, job_repo: JobRepoDep, dto: UpdateJobDTO):

    fields_to_update = {}

    dto_raw = dto.model_dump()
    for key in dto_raw:
        if dto_raw[key] is not None:
            fields_to_update[key] = dto_raw[key]

    updated_job = job_repo.update({ "id": id, "user_id": user.id }, fields_to_update)

    {
        "id": updated_job.id,
        "title": updated_job.title,
        "company": updated_job.company,
        "platform": updated_job.platform,
        "description": updated_job.description
    }

def delete(id: int, user: User, job_repo: JobRepoDep):
    has_deleted = job_repo.delete(id, user.id)

    if not has_deleted:
        raise HTTPException(status_code=404, detail="Job not found")

    return {
        "message": "Job deleted successfully"
    }