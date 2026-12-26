from pydantic import BaseModel, Field, EmailStr, field_validator

class LoginDTO(BaseModel):

    username_or_email: str = Field(..., description="Username or email to login", min_length=2)
    password: str = Field(..., description="The password to login", min_length=2)


class RegisterDTO(BaseModel):
    first_name: str = Field(..., min_length=2, max_length=100, description="The first name of the user")
    last_name: str = Field(max_length=100, description="The last name of the user")
    username: str = Field(..., min_length=2, max_length=100, description="The username of the user")
    email: EmailStr = Field(..., description="The email of the user")
    password: str = Field(..., min_length=6, description="The password for the platform")

    @field_validator("first_name")
    @classmethod
    def first_name_validator(cls, value: str):
        if not value.isalpha():
            raise ValueError("First name must contain only alphabets")
        
        return value
    
    @field_validator("last_name")
    @classmethod
    def last_name_validator(cls, value: str):
        if not value.isalpha():
            raise ValueError("Last name must contain only alphabets")
        
        return value

    @field_validator("username")
    @classmethod    
    def username_validator(cls, value: str):
        allowed_special_chars = ["-", "_"]
        for char in value:
            if not char.isalnum() and char not in allowed_special_chars:
                raise ValueError("Username can contain numbers, alphabets, hypens (-) and underscores (_)")
        
        return value
    
    @field_validator("password")
    @classmethod
    def password_validator(cls, value: str):
        checks = { "has_lowercase_alphabet": False, "has_number": False, "has_uppercase_alphabet": False, "has_special_character": False }
        for char in value:

            if False not in list(checks.values()):
                break

            if char.isalpha():
                if char.islower():
                    checks["has_lowercase_alphabet"] = True
                else:
                    checks["has_uppercase_alphabet"] = True
            elif char.isdigit():
                checks["has_number"] = True
            elif not char.isspace():
                checks["has_special_character"] = True 

        if False in list(checks.values()):
            raise ValueError("Password must contain atleast 1 lowercase alphabet, 1 uppercase alphabet, 1 digit and 1 special character")

        return value
    