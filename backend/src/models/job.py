from src.database.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Text
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .resume import Resume

class Job(Base):
    __tablename__ = "jobs"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(256), nullable=False)
    company: Mapped[str] = mapped_column(String(256), nullable=False)
    platform: Mapped[str] = mapped_column(String(256), nullable=True)
    cover_letter: Mapped[str] = mapped_column(Text, nullable=True)
    resume: Mapped["Resume | None"] = relationship(
        back_populates="job",
        uselist=False,
        cascade= "all, delete-orphan"
    )