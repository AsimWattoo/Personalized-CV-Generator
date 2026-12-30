from pydantic import BaseModel, Field

class CreateJobDTO(BaseModel):
    title: str = Field(..., description="The title of the job")
    description: str = Field(..., description="The job description containing roles, responsibilities and requirements")
    company: str = Field(..., description="The name of the company hiriing. In case of a talent acquisition company, if no final company name is available use the acquisition company name")
    platform: str = Field(..., description="The platform where the job was applied at")

class UpdateJobDTO(BaseModel):
    title: str = Field(description="The title of the job")
    description: str = Field(description="The job description containing roles, responsibilities and requirements")
    company: str = Field(description="The name of the company hiriing. In case of a talent acquisition company, if no final company name is available use the acquisition company name")
    platform: str = Field(description="The platform where the job was applied at")