from fastapi import FastAPI
from SRC.backend.routes import api_route
from SRC.backend.db import Base, engine
from SRC.backend.users_data_model import UserModel, ChatModel

Base.metadata.create_all(engine)


app = FastAPI(
    title="RAG API",
    description="Corrective Retrieval-Augmented Generation",
    version="1.0.0"
)

app.include_router(api_route)


