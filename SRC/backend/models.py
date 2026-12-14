from pydantic import BaseModel, EmailStr

class AccountCreateCredentials(BaseModel):
    full_name: str
    email_id: EmailStr
    user_name: str  
    password: str


class LoginCredentials(BaseModel):
    email_id: EmailStr
    password: str