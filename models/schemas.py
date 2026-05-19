# models/schemas.py
from pydantic import BaseModel, Field
from typing import Optional

class LokasiPoint(BaseModel):
    latitude: float
    longitude: float

class MahasiswaInput(BaseModel):
    nama: str
    semester: int
    kos_id: str
    lokasi_kos: LokasiPoint
    cafe_nama: str
    lokasi_cafe: LokasiPoint
    rating_cafe: float = Field(ge=0, le=5)
    tersedia_wifi: bool
    tersedia_ac: bool
    buka_24jam: bool
    edge_weight: Optional[float] = Field(default=None, ge=0)