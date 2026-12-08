
class PredictionException(Exception):
    """Base exception for prediction errors."""


class InvalidImageException(PredictionException):
    """Raised when the uploaded image is invalid."""


class ModelNotAvailableException(PredictionException):
    """Raised when the ML model is unavailable."""

#Tujuannya agar error aplikasi memiliki identitas yang jelas dan tidak semuanya ditangani sebagai error umum.