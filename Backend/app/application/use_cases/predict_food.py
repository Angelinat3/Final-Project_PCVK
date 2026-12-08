
from app.application.interfaces.food_classifier import FoodClassifier
from app.domain.entities.prediction import Prediction


class PredictFood:

    def __init__(self, classifier: FoodClassifier):
        self.classifier = classifier

    def execute(self, image_bytes: bytes) -> Prediction:
        if not image_bytes:
            raise ValueError("Image cannot be empty")

        return self.classifier.predict(image_bytes)

#PredictFood tidak bergantung langsung pada Scikit-learn.
#Ini adalah salah satu penerapan Dependency Inversion Principle