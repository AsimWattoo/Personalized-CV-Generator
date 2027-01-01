from fastapi import HTTPException
from src.models import User, Resume, ResumeSection
from src.dependencies import ResumeRepoDep
from src.dtos import CreateResumeDTO, UpdateResumeDTO

def get(id: int, user: User, resume_repo: ResumeRepoDep):
    resume = resume_repo.get(user.id, { "id": id })

    if resume is None:
        raise HTTPException(status_code=404, detail="Resume not found")

    return resume

def get_resume_for_job(job_id: int, user: User, resume_repo: ResumeRepoDep):
    resume = resume_repo.get(user.id, { "job_id": job_id })

    if resume is None:
        raise HTTPException(status_code=404, detail="Resume not found for the specified job")

    return resume

def create(user: User, create_dto: CreateResumeDTO, resume_repo: ResumeRepoDep):
    resume_to_create = Resume(
        title=create_dto.title,
        job_id=create_dto.job_id,
        sections=[
            ResumeSection(
                type=section.type,
                order=section.order,
                data=section.data
            ) 
            for section in create_dto.sections
        ]
    )
    created_resume = resume_repo.create(user.id, resume_to_create)

    return {
        "id": created_resume.id,
        "title": created_resume.title,
        "job_id": created_resume.job_id,
        "sections": created_resume.sections
    }

def update(id: int, user: User, update_dto: UpdateResumeDTO, resume_repo: ResumeRepoDep):
    updated_resume = resume_repo.update(user.id, { "id": id }, update_dto.model_dump(mode='json'))
    return {
        "id": updated_resume.id,
        "title": updated_resume.title,
        "job_id": updated_resume.job_id
    }

def delete(id: int, user: User, resume_repo: ResumeRepoDep):
    is_deleted = resume_repo.delete(id, user.id)

    if not is_deleted:
        raise HTTPException(status_code=404, detail="Resume not found")

    return {
        "message": "Resume deleted successfully"
    }