from fastapi import APIRouter, Depends, status, Header
from SRC.backend.users_schema import RegistrationSchema, LoginSchema, UserResponseSchem, ChatSchema, ChatCreateResponse
from SRC.backend.users_data_model import UserModel
from sqlalchemy.orm import Session
from SRC.backend.db import get_db
from SRC.backend import controllers
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer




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


@api_route.get("/is_authenticate", status_code=status.HTTP_200_OK)
def is_authorization(current_user=Depends(controllers.is_auth)):
    return controllers.is_auth(current_user)


# chat route
@api_route.post("/rag_chat", response_model= ChatCreateResponse, status_code=status.HTTP_200_OK)
def chat(body:ChatSchema, db:Session=Depends(get_db), current_user= Depends(controllers.is_auth)):
    return controllers.chat_function(body, db, current_user)