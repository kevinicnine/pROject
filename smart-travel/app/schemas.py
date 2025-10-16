from pydantic import BaseModel
from typing import List, Optional

class CategoryOut(BaseModel):
    id: int
    code: str
    name: str

    class Config:
        from_attributes = True

class PoiOut(BaseModel):
    id: int
    name: str
    lat: float | None = None
    lng: float | None = None
    address: str | None = None
    city: str | None = None
    source: str | None = None
    rating_avg: float | None = None
    rating_count: int | None = None
    categories: List[CategoryOut] = []

    class Config:
        from_attributes = True
