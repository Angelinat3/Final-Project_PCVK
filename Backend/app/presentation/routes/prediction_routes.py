
from fastapi import APIRouter

router = APIRouter(
    prefix="/api/v1/predictions",
    tags=["Food Prediction"]
)


@router.get("/status")
async def prediction_status():
    return {
        "success": True,
        "message": "Prediction endpoint is being prepared"
    }
