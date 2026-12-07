from contextlib import asynccontextmanager
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.database.connection import (
    get_session_factory,
    initialize_database,
)
from backend.routes.analytics import router as analytics_router
from backend.routes.datasets import router as datasets_router
from backend.routes.matching import router as matching_router
from backend.routes.reports import router as reports_router
from backend.routes.reviews import router as reviews_router
from backend.routes.uploads import router as uploads_router
from backend.services.reviewer_service import seed_reviewer_profiles


@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_database()
    with get_session_factory()() as session:
        seed_reviewer_profiles(session)
    yield


app = FastAPI(
    title="Garment Intelligence API",
    description="AI-powered garment feedback analysis",
    version="1.0",
    lifespan=lifespan,
)

frontend_origins = [
    origin.strip()
    for origin in os.environ.get(
        "GARMENT_FRONTEND_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173",
    ).split(",")
    if origin.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=frontend_origins,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

app.include_router(uploads_router)
app.include_router(datasets_router)
app.include_router(reviews_router)
app.include_router(analytics_router)
app.include_router(reports_router)
app.include_router(matching_router)


@app.get("/")
def home():
    return {"message": "Garment Intelligence API is running"}
