from typing import Any
from src.database.database import Base

def convert_dict_to_conditions(model: type[Base], fields: dict[str, Any]) -> list:
    return [
        getattr(model, field) == value
        for field, value in fields.items()
    ]