from fastapi import APIRouter, File, HTTPException, UploadFile

from app.config import (
    ALLOWED_IMAGE_CONTENT_TYPES,
    MAX_UPLOAD_SIZE,
)
from app.application.use_cases.predict_food import PredictFood
from app.presentation.controllers.prediction_controller import (
    PredictionController,
)
from app.presentation.schemas.prediction_response import (
    PredictionResponse,
)
from app.infrastructure.ml.sklearn_food_classifier import (
    SklearnFoodClassifier,
)


router = APIRouter(
    prefix="/api/v1/predictions",
    tags=["Food Prediction"],
)

# Initialize model and dependencies once
classifier = SklearnFoodClassifier()
predict_food = PredictFood(classifier)
controller = PredictionController(predict_food)


@router.get("/status")
async def prediction_status():
    return {
        "success": True,
        "message": "Prediction endpoint is ready",
    }


@router.post("/predict", response_model=PredictionResponse)
async def predict_food_image(file: UploadFile = File(...)):

    try:
        # Validate file content type
        if file.content_type not in ALLOWED_IMAGE_CONTENT_TYPES:
            raise HTTPException(
                status_code=415,
                detail="Unsupported image format. Use JPG, PNG, or WEBP.",
            )

        # Read at most 10 MB + 1 byte
        image_bytes = await file.read(MAX_UPLOAD_SIZE + 1)

        if len(image_bytes) > MAX_UPLOAD_SIZE:
            raise HTTPException(
                status_code=413,
                detail="Image exceeds the maximum file size of 10 MB.",
            )

        if not image_bytes:
            raise HTTPException(
                status_code=400,
                detail="Uploaded image is empty.",
            )

        # Run prediction
        prediction = controller.predict(image_bytes)

        return PredictionResponse(
            success=True,
            prediction=prediction.food_class.value,
            confidence=prediction.confidence,
            class_probabilities=prediction.class_probabilities,
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )

    finally:
        await file.close()