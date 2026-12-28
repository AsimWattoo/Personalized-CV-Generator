from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.database.database import Base

class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    username: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    email: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(256), nullable=False)

    profile_sections: Mapped[list["ProfileSection"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan"
    )
