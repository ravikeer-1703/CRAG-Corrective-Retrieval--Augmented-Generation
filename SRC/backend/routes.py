from fastapi import APIRouter, Depends, status, Header, Request
from SRC.backend.users_schema import RegistrationSchema, LoginSchema, UserResponseSchem, ChatSchema, ChatCreateResponse
from SRC.backend.users_data_model import UserModel
from sqlalchemy.orm import Session
from SRC.backend.db import get_db
from SRC.backend import controllers
from SRC.backend.utiles import is_authorised_user


api_route = APIRouter()


# Health check route
@api_route.get("/health")
def health_check(db: Session = Depends(get_db)):
    return controllers.health_check(db)

# Home page route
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


# chat route
@api_route.post("/rag_chatbot",  status_code=status.HTTP_200_OK)
def chat(body:ChatSchema, db:Session=Depends(get_db), current_user:UserModel= Depends(is_authorised_user)):
    return controllers.chat_function(body, db, current_user)

# Previous chat history route
@api_route.get("/chat_history", status_code=status.HTTP_200_OK)
def chat_history(db:Session=Depends(get_db), current_user:UserModel=Depends(is_authorised_user)):
    return controllers.chat_history(db, current_user)