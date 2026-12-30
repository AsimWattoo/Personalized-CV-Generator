from pydantic import BaseModel, Field, EmailStr, ConfigDict, model_validator, field_validator
from datetime import date
from typing import Literal
import re

type SkillLevel = Literal["beginner", "intermediate", "advanced"]
url_regex = re.compile(r"^https?://.*$")


class Location(BaseModel):
    model_config = ConfigDict(extra="forbid")
    city: str = Field(..., description="The current city where the user resides")
    country: str = Field(..., description="The current country where the user resides")

class BioSection(BaseModel):
    model_config = ConfigDict(extra="forbid")
    first_name: str = Field(..., description="The first name of the user")
    last_name: str = Field(..., description="The last name of the user")
    phone_number: str = Field(..., description="The contact number for the user")
    email: EmailStr = Field(..., description="The email for the user")
    location: Location = Field(..., description="The current location of the user")

    linked_in_profile_url: str = Field(description="The link to the user's LinkedIn profile")
    github_url: str = Field(description="The link to user's github profile")
    portfolio_url: str = Field(description="The link to the user's portoflio website")

    summary: str = Field(..., description="The summary of the user's work")

    @field_validator("linked_in_profile_url")
    @classmethod
    def validate_linked_in_profile_url(cls, value):
        if not value:
            return value

        if url_regex.fullmatch(value):
            return value
        else:
            raise ValueError("LinkedIn Url must be formatted properly")

    @field_validator("github_url")
    @classmethod
    def validate_github_url(cls, value):
        if not value:
            return value

        if url_regex.fullmatch(value):
            return value
        else:
            raise ValueError("Github Url must be formatted properly")

    @field_validator("portfolio_url")
    @classmethod
    def validate_portfolio_url(cls, value):
        if not value:
            return value

        if url_regex.fullmatch(value):
            return value
        else:
            raise ValueError("Portfolio Url must be formatted properly")

class Duration(BaseModel):
    model_config = ConfigDict(extra="forbid")
    is_ongoing: bool = Field(..., description="Indicates whether the experience is ongoing or not")
    start_date: date = Field(..., description="The start date")
    end_date: date = Field(default=None, description="The end date. Its optional if the duration is marked as is_ongoing")

    @model_validator(mode="after")
    def validate_end_date(self):
        if self.end_date is None and not self.is_ongoing:
            raise ValueError("End date should be specified if the item is not ongoing")

        return self 

class WorkExperienceItem(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: str = Field(..., description="The title for the job/activity")
    company: str = Field(..., description="The company or organization where the experience was")
    experience_duration: Duration = Field(..., description="The duration of the experience")
    description: str = Field(..., description="The summary of tasks, achievements and results from the experience")

class WorkExperienceSection(BaseModel):
    model_config = ConfigDict(extra="forbid")
    work_experiences: list[WorkExperienceItem] = Field(description='A list of experiences arranged in chronological order from earliest to oldest', default=[])

class EducationItem(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: str = Field(..., description="The title of the education received")
    institute: str = Field(..., description="The name of the institute where education is received")
    duration: Duration = Field(..., description="The duration of the education")
    description: str = Field(..., description="The summary of education received and skills learned")

class EducationSection(BaseModel):
    model_config = ConfigDict(extra='forbid')
    educations: list[EducationItem] = Field(description="The list of educations received by a person", default=[])

class SkillItem(BaseModel):
    model_config = ConfigDict(extra='forbid')
    name: str = Field(..., description="The name of the skills")
    level: SkillLevel = Field(..., description="The level of the skill being possessed")

class SkillsSection(BaseModel):
    model_config = ConfigDict(extra="forbid")
    skills: list[SkillItem] = Field(description="The list of skills possessed by the user", default=[])

class Project(BaseModel):
    model_config = ConfigDict(extra='forbid')
    title: str = Field(..., description="The title of the project")
    role: str = Field(..., description="The role of the user in the project")
    skills_used: list[str] = Field(..., description="The list of skills used in this project")
    description: str = Field(..., description="The description of what the project was, what was done, the results and experiences")
    duration: Duration = Field(description="The duration when the project was taken on")

class ProjectsSection(BaseModel):
    model_config = ConfigDict(extra="forbid")
    projects: list[Project] = Field(description="The list of the projects the user did", default=[])

class Certificate(BaseModel):
    model_config = ConfigDict(extra='forbid')
    name: str = Field(..., description="The name of the certificate")
    institute: str = Field(..., description="The name of the certificate issuing institute")
    date_received: date = Field(..., description="The date when the certificate was achieved")
    skills: list[str] = Field(..., description="The list of the skills learned in the certificate")
    link: str = Field(description="The link to the online hosted certificate")

    @field_validator("link")
    @classmethod
    def validate_url(cls, value):
        if not value:
            return value

        if url_regex.fullmatch(value):
            return value
        else:
            raise ValueError("Certificate link must be formatted properly")

class CertificatesSection(BaseModel):
    model_config = ConfigDict(extra='forbid')
    certificates: list[Certificate] = Field(description="The list of certificates obtained by the user", default=[])


type ProfileSectionData = BioSection | WorkExperienceSection | EducationSection | SkillsSection | ProjectsSection | CertificatesSection
