
from app.application.use_cases.predict_food import PredictFood
from app.domain.entities.prediction import Prediction


class PredictionController:

    def __init__(self, predict_food: PredictFood):
        self.predict_food = predict_food

    def predict(self, image_bytes: bytes) -> Prediction:
        return self.predict_food.execute(image_bytes)
