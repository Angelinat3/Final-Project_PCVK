
from pydantic import BaseModel, Field


class PredictionResponse(BaseModel):
    success: bool
    prediction: str
    confidence: float = Field(ge=0, le=1)
    class_probabilities: dict[str, float] | None = None

"""
Mengapa menggunakan Pydantic?
 - Memvalidasi data response.
 - Memastikan tipe data sesuai.
 - Mempermudah integrasi FastAPI.
 - Menghasilkan dokumentasi Swagger otomatis.
"""