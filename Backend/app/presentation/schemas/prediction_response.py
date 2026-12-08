
from pydantic import BaseModel, Field
from typing import Optional


class PredictionResponse(BaseModel):
    success: bool
    prediction: str
    confidence: Optional[float] = Field(
        default=None,
        ge=0,
        le=1
    )
    class_probabilities: Optional[dict[str, float]] = None
"""
Mengapa menggunakan Pydantic?
 - Memvalidasi data response.
 - Memastikan tipe data sesuai.
 - Mempermudah integrasi FastAPI.
 - Menghasilkan dokumentasi Swagger otomatis.
"""