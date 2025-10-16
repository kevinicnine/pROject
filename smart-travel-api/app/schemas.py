from typing import List, Dict, Optional

from pydantic import BaseModel, EmailStr


# ---------- Auth ----------
class RegisterIn(BaseModel):
    username: str
    email: EmailStr
    password: str


class CaptchaOut(BaseModel):
    captcha_id: str
    image_data_url: str


class LoginIn(BaseModel):
    username: str
    password: str
    captcha_code: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ---------- Spots / Recommend ----------
class SpotOut(BaseModel):
    id: int
    name: str
    city: str
    rating: float
    categories: List[str]
    similarity: Optional[float] = None


class RecommendIn(BaseModel):
    vector: Dict[str, float]  # 例如 {"natural_national_park": 0.8, "food_cafe": 0.7}
    top_k: int = 6


class RecommendByKeywordIn(BaseModel):
    keywords: str | List[str]
    top_k: int = 6
    extra_texts: List[str] = []


# ---------- Itinerary ----------
class ItineraryItem(BaseModel):
    slot: str        # morning / noon / afternoon / evening
    start: str       # "09:00"
    name: str
    stay_min: int


class ItineraryOut(BaseModel):
    day: int
    items: List[ItineraryItem]


class SpotKeywordVectorIn(BaseModel):
    name: str
    description: Optional[str] = None
    city: Optional[str] = None
    tags: List[str] = []
    extra_texts: List[str] = []


class SpotKeywordVectorOut(BaseModel):
    vector: Dict[str, float]
    raw_scores: Dict[str, float]
    matched_keywords: Dict[str, List[str]]
