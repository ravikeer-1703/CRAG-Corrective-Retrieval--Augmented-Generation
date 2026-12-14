from fastapi import FastAPI
from SRC.backend.routes import api_route


app = FastAPI(
    title="RAG API",
    description="Corrective Retrieval-Augmented Generation",
    version="1.0.0"
)

app.include_router(api_route)


