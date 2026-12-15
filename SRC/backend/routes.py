from fastapi import APIRouter, Depends, status, Request, Header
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



# User Login route
@api_route.post("/login", status_code=status.HTTP_200_OK)
def user_login(body:LoginSchema, db:Session=Depends(get_db)):
    return controllers.users_login(body, db)

