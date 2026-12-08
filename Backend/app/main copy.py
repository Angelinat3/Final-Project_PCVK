from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import FRONTEND_ORIGINS
from app.presentation.routes.prediction_routes import (
    router as prediction_router,
)


app = FastAPI(
    title="Food Recognition API",
    description="REST API for Indonesian Food Classification",
    version="1.0.0",
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=FRONTEND_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "Accept"],
)

app.include_router(prediction_router)


@app.get("/")
async def root():
    return {
        "success": True,
        "message": "Food Recognition API is running",
    }


@app.get("/health")
async def health_check():
    return {
        "success": True,
        "status": "healthy",
        "application": "Food Recognition API",
    }