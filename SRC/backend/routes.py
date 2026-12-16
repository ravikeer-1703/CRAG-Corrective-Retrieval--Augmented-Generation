from fastapi import APIRouter, Depends, status, Header, Request
from SRC.backend.users_schema import RegistrationSchema, LoginSchema, UserResponseSchem, ChatSchema, ChatCreateResponse
from SRC.backend.users_data_model import UserModel
from sqlalchemy.orm import Session
from SRC.backend.db import get_db
from SRC.backend import controllers
from SRC.backend.utiles import is_authorised_user




api_route = APIRouter()


@api_route.get("/")
def home():
    return {"message": "CRAG API is running"}

# Registration route
@api_route.post("/registration", response_model=UserResponseSchem, status_code=status.HTTP_201_CREATED)
def user_registration(body:RegistrationSchema, db:Session=Depends(get_db)):
    return controllers.user_registration(body, db)


# User Login route
@api_route.post("/login", status_code=status.HTTP_200_OK)
def user_login(body:LoginSchema, db:Session=Depends(get_db)):
    return controllers.users_login(body, db)

# # Authorization route
# @api_route.get("/is_authenticate", status_code=status.HTTP_200_OK)
# def is_authorization(request:Request, db:Session=Depends(get_db), header:str=Header(None)):
#     return controllers.is_auth(request, db, header)


# chat route
@api_route.post("/rag_chatbot", response_model= ChatCreateResponse, status_code=status.HTTP_200_OK)
def chat(body:ChatSchema, db:Session=Depends(get_db), current_user:UserModel= Depends(is_authorised_user)):
    return controllers.chat_function(body, db, current_user)