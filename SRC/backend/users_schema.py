from pydantic import BaseModel, EmailStr

class RegistrationSchema(BaseModel):
    full_name: str
    email_id: EmailStr
    user_name: str  
    password: str


class LoginSchema(BaseModel):
    user_name: str
    password: str


class UserResponseSchem(BaseModel):
    full_name: str
    email_id: EmailStr
    user_name: str  
    user_id: int
 