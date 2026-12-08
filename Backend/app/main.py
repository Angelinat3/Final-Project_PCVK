
from fastapi import FastAPI

from app.presentation.routes.prediction_routes import router as prediction_router

app = FastAPI(
    title="Food Recognition API",
    description="REST API for Indonesian Food Classification",
    version="1.0.0"
)


app.include_router(prediction_router)


@app.get("/")
async def root():
    return {
        "success": True,
        "message": "Food Recognition API is running"
    }


@app.get("/health")
async def health_check():
    return {
        "success": True,
        "status": "healthy",
        "application": "Food Recognition API"
    }
