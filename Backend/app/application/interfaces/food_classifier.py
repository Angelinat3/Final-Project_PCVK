
from abc import ABC, abstractmethod

from app.domain.entities.prediction import Prediction


class FoodClassifier(ABC):

    @abstractmethod
    def predict(self, image_bytes: bytes) -> Prediction:
        """
        Classify food image.

        Args:
            image_bytes: Raw image bytes.

        Returns:
            Prediction entity.
        """
        pass

#Kita membuat kontrak bahwa setiap classifier harus memiliki method predict().
#Nantinya Scikit-learn akan mengimplementasikan interface ini. Jadi Use Case tidak perlu mengetahui algoritma yang digunakan.