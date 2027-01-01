from fastapi import HTTPException
from src.models import ResumeSection, Resume, Job, User
from sqlalchemy.orm import Session
from sqlalchemy import select, update, delete
from src.utils import convert_dict_to_conditions
from typing import Any
from src.repos import ResumeRepo
from sqlalchemy.exc import IntegrityError

class ResumeSectionRepo():

    db: Session
    resume_repo: ResumeRepo

    def __init__(self, db: Session, resume_repo: ResumeRepo):
        self.db = db
        self.resume_repo = resume_repo

    def get(self, user_id: int, query_fields: dict[str, Any]) -> ResumeSection | None:
        conditions = convert_dict_to_conditions(query_fields)
        query = (
            select(ResumeSection)
            .where(
                ResumeSection.resume.any(
                    Resume.job.any(
                        Job.user.any(
                            User.id == user_id
                        )
                    )
                )
            )
            .where(*conditions)
        )

        result = self.db.execute(query).scalar_one_or_none()
        return result

    def get_all(self, user_id: int, query_fields: dict[str, Any]) -> list[ResumeSection]:
        conditions = convert_dict_to_conditions(query_fields)
        query = (
            select(ResumeSection)
            .where(
                ResumeSection.resume.any(
                    Resume.job.any(
                        Job.user.any(
                            User.id == user_id
                        )
                    )
                )
            )
            .where(*conditions)
        )

        results = self.db.execute(query).scalars()
        return results or []

    def create(self, user_id: int, resume_id: int, section: dict[str, Any]) -> ResumeSection:

        resume = self.resume_repo.get(user_id, { "id": resume_id })

        if resume is None:
            raise HTTPException(status_code=404, detail="Resume not found")
        
        resume_section = ResumeSection(
            resume_id=resume_id,
            type=section.get("type"),
            order=section.get("order"),
            data=section.get("data")
        )

        self.db.add(resume_section)

        try:
            self.db.commit()
        except IntegrityError as exc:
            self.db.rollback()
            raise HTTPException(status_code=400, detail=exc.detail)

        self.db.refresh(resume_section)

        return resume_section

    def update(self, user_id: int, filters: dict[str, Any], update_fields: dict[str, Any]) -> ResumeSection:

        conditions = convert_dict_to_conditions(filters)

        query = (
            update(ResumeSection)
            .where(
                ResumeSection.resume.any(
                    Resume.job.any(
                        Job.user.any(
                            User.id == user_id
                        )
                    )
                )
            )
            .where(*conditions)
            .values(update_fields)
            .returning()
        )

        updated_section = self.db.execute(query).scalar_one_or_none()

        if updated_section is None:
            raise HTTPException(status_code=404, detail="Resume section not found")

        self.db.commit()
        self.db.refresh(updated_section)
        return updated_section
    
    def delete(self, id: int, user_id: int) -> bool:

        query = (
            delete(ResumeSection)
            .where(
                ResumeSection.resume.any(
                    Resume.job.any(
                        Job.user.any(
                            User.id == user_id
                        )
                    )
                ),
                ResumeSection.id == id
            )
        )

        result = self.db.execute(query)

        return result.rowcount > 0