from pathlib import Path

import joblib
import numpy as np

from app.application.interfaces.food_classifier import FoodClassifier
from app.domain.entities.food import FoodClass
from app.domain.entities.prediction import Prediction
from app.infrastructure.image_processing.image_preprocessor import (
    ImagePreprocessor,
)
from app.infrastructure.ml.feature_extractor import FeatureExtractor


class SklearnFoodClassifier(FoodClassifier):
    def __init__(self, model_path=None):
        if model_path is None:
            project_root = Path(__file__).resolve().parents[3]
            model_path = project_root / "models" / "best_model_v2.joblib"

        self.bundle = joblib.load(model_path)

        self.model = self.bundle["model"]
        self.label_map = self.bundle["label_map"]

        self.id_to_name = {
            int(label_id): class_name
            for class_name, label_id in self.label_map.items()
        }

        self.preprocessor = ImagePreprocessor()
        self.feature_extractor = FeatureExtractor(self.bundle)

    def predict(self, image_bytes: bytes) -> Prediction:
        # 1. Preprocess uploaded image
        image_rgb = self.preprocessor.preprocess_bytes(image_bytes)

        # 2. Extract 872 features
        features = self.feature_extractor.extract(image_rgb)

        # 3. Predict class using trained pipeline
        feature_vector = features.reshape(1, -1)
        predicted_label = int(self.model.predict(feature_vector)[0])

        # 4. Map numeric label to FoodClass
        class_name = self.id_to_name.get(predicted_label)

        if class_name is None:
            raise ValueError(
                f"Unknown predicted label: {predicted_label}"
            )

        food_class = FoodClass(class_name)

        # SVC was trained without probability=True.
        # Therefore, calibrated confidence is not available.
        return Prediction(
            food_class=food_class,
            confidence=None,
            class_probabilities=None,
        )