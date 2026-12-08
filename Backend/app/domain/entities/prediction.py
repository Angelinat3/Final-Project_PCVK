
from dataclasses import dataclass
from typing import Optional

from app.domain.entities.food import FoodClass


@dataclass(frozen=True)
class Prediction:
    food_class: FoodClass
    confidence: float
    class_probabilities: Optional[dict[str, float]] = None

    def __post_init__(self):
        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError(
                "Confidence must be between 0 and 1"
            )

        if self.class_probabilities is not None:
            for probability in self.class_probabilities.values():
                if not 0.0 <= probability <= 1.0:
                    raise ValueError(
                        "Probability must be between 0 and 1"
                    )

#Karena kita membutuhkan objek yang merepresentasikan hasil prediksi, bukan sekadar dictionary JSON.