from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from typing import Any
from src.models import User
from sqlalchemy.orm import Session
from sqlalchemy import select, update, delete

class UserRepo():

    database: Session

    def __init__(self, database: Session):
        self.database = database

    def get(self, query: dict[str, Any]) -> User | None:
        conditions = [
            getattr(User, field) == value
            for field, value in query.items()
        ]

        query = select(User).where(*conditions)
        return self.database.scalar(query)

    # Retrieves the user by id
    def get_by_id(self, id: int) -> User | None:
        query = (
            select(User)
            .where(User.id == id)
        )
        return self.database.scalar(query)

    # Retrieves the user by email
    def get_by_email(self, email: str) -> User | None:
        query = (
            select(User)
            .where(User.email == email)
        )
        return self.database.scalar(query)

    # Retrieves the user by username
    def get_by_username(self, username: str) -> User | None:
        query = (
            select(User)
            .where(User.username == username)
        )
        return self.database.scalar(query)

    # Creates a user given the data
    def create_user(self, data: dict[str, Any]) -> User:
        if not data.get("email") or not data.get("password_hash") or not data.get("username") or not data.get("first_name") or not data.get("last_name"):
            raise HTTPException(status_code=400, detail="Fields email, username, password_hash, first_name and last_name are required")

        user = User(**data)

        # Creating the user
        self.database.add(user)

        try:
            self.database.commit()
        except IntegrityError as e:
            self.database.rollback()
            raise HTTPException(status_code=400, detail=e.detail)

        self.database.refresh(user)

        return user

    # Updates a user
    def update_user(self, id: int, field_to_update: dict[str, Any]) -> User:

        query = (
            update(User)
            .where(User.id == id)
            .values(**field_to_update)
            .returning(User)
        )

        updated_user = self.database.execute(query).scalar_one_or_none()

        if not updated_user:
            raise HTTPException(status_code=404, detail="User not found")

        self.database.commit()
        self.database.refresh(updated_user)
        return updated_user

    # Deletes a user
    def delete_user(self, id: int) -> bool:
        query = (
            delete(User)
            .where(User.id == id)
        )

        result = self.database.execute(query)
        self.database.commit()

        if result.rowcount == 0:
            return False

        return True
