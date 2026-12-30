from enum import Enum
from src.database.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Enum as SQLEnum, ForeignKey, CheckConstraint
from sqlalchemy.dialects.postgresql import JSONB
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .user import User

class ProfileSectionType(Enum):
    BIO = "bio"
    WORK = "work"
    EDUCATION = "education"
    SKILLS = "skills"
    PROJECTS = "projects"
    CERTIFICATIONS = "certifications"

class ProfileSection(Base):
    __tablename__ = "profile_sections"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    type: Mapped[ProfileSectionType] = mapped_column(SQLEnum(ProfileSectionType, name="profile_section_type"), default=ProfileSectionType.BIO, nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    order: Mapped[int] = mapped_column(CheckConstraint("order > 0", name= "order_check_constraint"), nullable=False, default=1)
    data: Mapped[dict] = mapped_column(JSONB, default=dict)

    user: Mapped["User"] = relationship(back_populates="profile_sections")
