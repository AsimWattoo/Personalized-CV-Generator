from fastapi import HTTPException
from src.repos import JobRepo
from sqlalchemy.orm import Session, joinedload, selectinload
from sqlalchemy import select, update, delete
from src.models import Resume, Job, User
from typing import Any
from src.utils import convert_dict_to_conditions
from src.enums import RelationshipType
from sqlalchemy.exc import IntegrityError

class ResumeRepo():

    db: Session
    job_repo: JobRepo
    fill_fields_map = {
        "job": RelationshipType.ONE_TO_ONE,
        "section": RelationshipType.ONE_TO_MANY
    }

    def __init__(self, db: Session, job_repo: JobRepo):
        self.db = db
        self.job_repo = job_repo

    def get(self, user_id: int, query_fields: dict[str, Any], fill_fields: list[str] = []) -> Resume | None:
        
        if len(fill_fields) > 0:
            valid_fields = list(self.fill_fields_map.keys())
            for field in fill_fields:
                if field not in valid_fields:
                    raise ValueError(f"Invalid fill field '{field}' detected. Fill fields for resume can be {",".join(valid_fields)}")
        
        conditions = convert_dict_to_conditions(query_fields)

        query = (
            select(Resume)
        )

        load_options = []
        for field in fill_fields:
            rel_type = self.fill_fields_map[field]
            column = getattr(Resume, field)
            if rel_type == RelationshipType.ONE_TO_ONE or rel_type == RelationshipType.ONE_TO_MANY:
                load_options.append(joinedload(column))
            else:
                load_options.append(selectinload(column))
        
        if len(load_options) > 0:
            query = query.options(*load_options)

        query = (
            query
            .where(
                Resume.job.any(
                    Job.user.any(User.id == user_id)
                )
            )
            .where(*conditions)
        )

        return self.db.execute(query).scalar_one_or_none()

    def get_all(self, user_id: int, query_fields: dict[str, Any]) -> list[Resume]:
        conditions = convert_dict_to_conditions(query_fields)
        query = (
            select(Resume)
            .where(
                Resume.job.any(
                    Job.user.any(User.id == user_id)
                )
            )
            .where(*conditions)
        )
        return self.db.execute(query).all() or []

    def create(self, user_id: int, resume: Resume) -> Resume:
        new_resume = Resume(
            title=resume.title,
            job_id=resume.job_id,
            sections=resume.sections
        )

        # Verifying whether the job belongs to the user or not
        job = self.job_repo.get({ "user_id": user_id, "id": new_resume.job_id })

        if job is None:
            raise HTTPException(status_code=404, detail=f"Job for id '{new_resume.job_id}' does not exist")

        self.db.add(new_resume)

        try:
            self.db.commit()
        except IntegrityError as exc:
            self.db.rollback()
            raise HTTPException(status_code=400, detail=exc.detail)
        
        self.db.refresh(new_resume, attribute_names=["sections"])

        return new_resume

    def update(self, user_id: int, query_fields: dict[str, Any], fields_to_update: dict[str, Any]) -> Resume:

        conditions = convert_dict_to_conditions(query_fields)

        update_query = (
            update(Resume)
            .where(
                Resume.job.any(
                    Job.user.any(
                        User.id == user_id
                    )
                )
            )
            .where(*conditions)
            .values(fields_to_update)
            .returning()
        )

        updated_resume = self.db.execute(update_query).scalar_one_or_none()

        if updated_resume is None:
            raise HTTPException(status_code=404, detail="Resume not found to update")
        
        self.db.commit()
        self.db.refresh(updated_resume)

        return updated_resume

    def delete(self, id: int, user_id: int) -> bool:
        query = (
            delete(Resume)
            .where(
                Resume.job.any(
                    Job.user.any(
                        User.id == user_id
                    )
                ),
                Resume.id == id
            )
        )

        result = self.db.execute(query)
        self.db.commit()

        return result.rowcount > 0
