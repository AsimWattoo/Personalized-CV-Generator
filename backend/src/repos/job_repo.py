from typing import Any
from fastapi import HTTPException
from src.models import Job
from sqlalchemy import select, update, delete
from sqlalchemy.orm import Session, joinedload
from sqlalchemy.exc import IntegrityError

class JobRepo():

    db: Session

    def __init__(self, db: Session):
        self.db = db

    def get(self, user_id: int, query_fields: dict[str, Any], fields_to_fill: list[str] = []) -> Job | None:
        fillable_fields = ["resume"]

        if fields_to_fill.__len__() > 0:
            for field in fields_to_fill:
                if field not in fillable_fields:
                    raise ValueError(f"Only {", ".join(fillable_fields)} are allowed as fillable fields")

        conditions = [
            getattr(Job, field) == value
            for field, value in query_fields.items()
        ]

        query = (
            select(Job)
        )

        if len(fields_to_fill) > 0:
            for field in fields_to_fill:
                query = query.options(joinedload(getattr(Job, field)))
        
        query = query.where(Job.user_id == user_id).where(*conditions)

        result = self.db.execute(query).scalar_one_or_none()
        return result

    def get_all(self, user_id: int, query_fields: dict[str, Any], sort_by: str = None, sort_ascending: bool = True, limit: int = 0, offset: int = 0) -> list[Job]:
        conditions = [
            getattr(Job, field) == value
            for field, value in query_fields.items()
        ]
        
        query = (
            select(Job)
            .where(Job.user_id == user_id)
            .where(*conditions)
        )

        if sort_by is not None:
            column = getattr(Job, sort_by)
            query = query.order_by(column.asc() if sort_ascending else column.desc())

        if offset > 0:
            query = query.offset(offset)

        if limit > 0:
            query = query.limit(limit)

        jobs = self.db.execute(query).scalars()
        return jobs

    def create(self, job: Job) -> Job:
        self.db.add(job)

        try:
            self.db.commit()
        except IntegrityError as exc:
            self.db.rollback()
            raise HTTPException(status_code=400, detail=exc.detail)
        
        self.db.refresh(job)

        return job

    def update(self, user_id: int, query: dict[str, Any], fields_to_update: dict[str, Any]) -> Job:
        conditions = [
            getattr(Job, field) == value
            for field, value in query.items()
        ]

        exec_query = (
            update(Job)
            .where(Job.user_id == user_id)
            .where(*conditions)
            .values(**fields_to_update)
            .returning()
        )

        updated_item = self.db.execute(exec_query).scalar_one_or_none()

        if updated_item is None:
            raise HTTPException(status_code=404, detail="Job not found")

        self.db.commit()

        self.db.refresh(updated_item)

        return updated_item

    def delete(self, id: int, user_id: int) -> bool:
        query = (
            delete(Job)
            .where(Job.id == id and Job.user_id == user_id)
        )

        result = self.db.execute(query)
        self.db.commit()

        if result.rowcount == 0:
            return False
        return True
        
