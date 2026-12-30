from src.models import ProfileSectionType
from typing import Any
from pydantic import BaseModel, Field, field_validator, model_validator
from src.data import ProfileSectionData, BioSection, WorkExperienceSection, EducationSection, SkillsSection, ProjectsSection, CertificatesSection

SECTIONS_MAP: dict[ProfileSectionType, type[BaseModel]] = {
    ProfileSectionType.BIO: BioSection,
    ProfileSectionType.WORK: WorkExperienceSection,
    ProfileSectionType.EDUCATION: EducationSection,
    ProfileSectionType.SKILLS: SkillsSection,
    ProfileSectionType.PROJECTS: ProjectsSection,
    ProfileSectionType.CERTIFICATIONS: CertificatesSection
}

class ProfileSectionCreateUpdateDTO(BaseModel):
    type: ProfileSectionType = Field(..., description="The type of the profile section")
    order: int = Field(..., description="The order for the profile section to appear")
    data: dict[str, Any] = Field(..., description= "The data for the profile section", default_factory={})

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
