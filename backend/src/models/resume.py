from src.database.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, CheckConstraint, String
from sqlalchemy.dialects.postgresql import JSONB, ENUM as PGEnum
from .profile_section import ProfileSectionType
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .job import Job

class ResumeSection(Base):
    __tablename__ = "resume_sections"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    type: Mapped[ProfileSectionType] = mapped_column(PGEnum(ProfileSectionType, name="profile_section_type", create_type=False), default=ProfileSectionType.BIO, nullable=False)
    resume_id: Mapped[int] = mapped_column(ForeignKey("resumes.id", ondelete="CASCADE"), nullable=False, index=True)
    order: Mapped[int] = mapped_column(CheckConstraint("order > 0", name= "order_check_constraint"), nullable=False, default=1)
    data: Mapped[dict] = mapped_column(JSONB, default=dict)

    resume: Mapped["Resume"] = relationship(back_populates="sections")

class Resume(Base):
    __tablename__ = "resumes"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(256), nullable=False)
    job_id: Mapped[int] = mapped_column(ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False, index=True)

    job: Mapped["Job"] = relationship(
        back_populates="resume"
    )

    sections: Mapped[list["ResumeSection"]] = relationship(
        back_populates="resume",
        cascade="all, delete-orphan"
    )