from fastapi import APIRouter
api_route = APIRouter()


@api_route.get("/")
def home():
    return {"message": "CRAG API is running"}