from pydantic import BaseModel, Field, Json, field_validator
from typing import Any

class ProfileSectionCreateUpdateDTO(BaseModel):
    order: int = Field(..., description="The order for the profile section to appear")
    data: dict[str, Any] = Field(..., description= "The data for the profile section", default_factory=dict)

    @field_validator("order")
    @classmethod
    def validate_order(cls, value):
        if value <= 0:
            raise ValueError("Order must be greater than 0")
        
        return value