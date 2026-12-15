from fastapi import APIRouter, Depends, status
from SRC.backend.users_schema import RegistrationSchema, LoginSchema, UserResponseSchem
from sqlalchemy.orm import Session
from SRC.backend.db import get_db
from SRC.backend import controllers




api_route = APIRouter()


@api_route.get("/")
def home():
    return {"message": "CRAG API is running"}




@api_route.post("/registration", response_model=UserResponseSchem, status_code=status.HTTP_201_CREATED)
def user_registration(body:RegistrationSchema, db:Session=Depends(get_db)):
    return controllers.user_registration(body, db)