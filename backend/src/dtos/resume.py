from src.models import ProfileSectionType
from pydantic import BaseModel, Field, field_validator, model_validator
from typing import Any
from .profile_section import SECTIONS_MAP

class CreateSectionWithResumeDTO(BaseModel):
    type: ProfileSectionType = Field(..., description="The type of the section")
    order: int = Field(..., description="The order of the resume section")
    data: dict[str, Any] = Field(..., description="The data for the resume section")

    @field_validator("order")
    @classmethod
    def validate_order(cls, value):
        if value <= 0:
            raise ValueError("Order must be greater than 0")
        
        return value

    @model_validator(mode="after")
    def validate_data(self) -> Any:
        model_cls = SECTIONS_MAP.get(self.type)
        if model_cls is None:
            return self
        
        self.data = model_cls.model_validate(self.data).model_dump(mode="json")
        return self

class CreateResumeDTO(BaseModel):
    title: str = Field(..., description="The title for the resume")
    job_id: int = Field(..., description="The job the resume belongs to")
    sections: list[CreateSectionWithResumeDTO] = Field(description="The list of sections to create with the resume", default=[])

class UpdateResumeDTO(BaseModel):
    title: str = Field(description="The title of the resume")