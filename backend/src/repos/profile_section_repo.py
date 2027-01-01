from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from src.models import ProfileSection, ProfileSectionType
from typing import Any
from sqlalchemy import select, update, delete

class ProfileSectionRepo():

    database: Session

    def __init__(self, db: Session):
        self.database = db

    # Gets a single item based on the query
    def get(self, user_id: int, query: dict[str, Any]) -> ProfileSection | None:
        
        conditions = [
            getattr(ProfileSection, field) == value
            for field, value in query.items()
        ]

        query = (
            select(ProfileSection)
            .where(ProfileSection.user_id == user_id)
            .where(*conditions)
        )

        profile_section = self.database.scalar(query)
        return profile_section

    # Gets all items based on the query
    def get_all(self, user_id: int, query: dict[str, Any], order_by: str = None, ascending: bool = True) -> list[ProfileSection]:
        conditions = [
            getattr(ProfileSection, field) == value
            for field, value in query.items()
        ]

        query = select(ProfileSection).where(ProfileSection.user_id == user_id).where(*conditions)

        if order_by is not None:
            column = getattr(ProfileSection, order_by)
            query = query.order_by(column.asc() if ascending else column.desc())

        profile_sections = self.database.execute(query).scalars().all()
        return profile_sections

    # Create a profile section
    def create(self, user_id: int, type: ProfileSectionType, order: int = 1, section_data: dict[str, Any] = {}) -> ProfileSection:
        profile_section = ProfileSection(
            type= type,
            user_id= user_id,
            order= order,
            data= section_data.copy()
        )

        self.database.add(profile_section)

        try:
            self.database.commit()
        except IntegrityError as exc:
            self.database.rollback()
            raise HTTPException(status_code=400, detail=exc.detail)

        self.database.refresh(profile_section)

        return profile_section

    # Updates the profile section
    def update(self, user_id: int, query_fields: dict[str, Any], fields_to_update: dict[str, Any]) -> ProfileSection:
        conditions = [
            getattr(ProfileSection, field) == value
            for field, value in query_fields.items()
        ]

        query = (
            update(ProfileSection)
            .where(ProfileSection.user_id == user_id)
            .where(*conditions)
            .values(**fields_to_update)
            .returning(ProfileSection)
        )

        updated_section = self.database.execute(query).scalar_one_or_none()

        if not updated_section:
            raise HTTPException(status_code=404, detail="Section not found to update")

        self.database.commit()
        self.database.refresh(updated_section)
        return updated_section

    # Deletes the profile section
    def delete(self, id: int, user_id: int) -> bool:
        query = delete(ProfileSection).where(ProfileSection.id == id, ProfileSection.user_id == user_id)
        result = self.database.execute(query)
        self.database.commit()

        if result.rowcount == 0:
            return False
        return True

