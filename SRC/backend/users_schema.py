from pydantic import BaseModel, EmailStr, ConfigDict
from typing import Optional
from datetime import datetime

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


# Request schema
class ChatSchema(BaseModel):
    question: str
    conversation_id: Optional[str] = None

# Response schema
class ChatResponse(BaseModel):
    id: int
    user_name:str
    conversation_id: str
    question: str
    answer: str
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

# Response schema for creating a new conversation
class ChatCreateResponse(BaseModel):
    conversation_id: str
    chat: ChatResponse