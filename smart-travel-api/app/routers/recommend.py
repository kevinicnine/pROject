import numpy as np
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..db import SessionLocal
from .. import models, schemas
from ..keyword_model import default_keyword_model

router = APIRouter(prefix="/recommend", tags=["recommend"])

FEATURES = list(default_keyword_model.classify(["sample"]).vector.keys())

def v_from_dict(d: dict) -> np.ndarray:
    return np.array([float(d.get(k, 0.0)) for k in FEATURES], dtype=float)

def cosine(a: np.ndarray, b: np.ndarray) -> float:
    na, nb = np.linalg.norm(a), np.linalg.norm(b)
    if na == 0 or nb == 0:
        return 0.0
    return float(np.dot(a, b) / (na * nb))

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def _recommend_spots(vector: dict, top_k: int, db: Session) -> list[schemas.SpotOut]:
    u = v_from_dict(vector)
    if not np.any(u):
        return []

    spots = db.query(models.Spot).all()
    if not spots:
        return []

    scored = []
    for s in spots:
        sv = v_from_dict(s.vector or {})
        scored.append((cosine(u, sv), s))
    scored.sort(key=lambda x: x[0], reverse=True)
    limit = max(0, min(top_k, len(scored)))
    if limit == 0:
        return []
    top = scored[:limit]
    return [schemas.SpotOut(
        id=s.id, name=s.name, city=s.city, rating=s.rating,
        categories=[c.name for c in s.categories],
        similarity=round(sim, 4)
    ) for sim, s in top]

@router.post("", response_model=list[schemas.SpotOut])
def recommend(body: schemas.RecommendIn, db: Session = Depends(get_db)):
    return _recommend_spots(body.vector, body.top_k, db)

@router.post("/keywords", response_model=list[schemas.SpotOut])
def recommend_by_keywords(body: schemas.RecommendByKeywordIn, db: Session = Depends(get_db)):
    texts: list[str] = []
    if isinstance(body.keywords, str):
        if body.keywords.strip():
            texts.append(body.keywords)
    else:
        texts.extend(t for t in body.keywords if t and t.strip())

    if body.extra_texts:
        texts.extend(t for t in body.extra_texts if t and t.strip())

    if not texts:
        return []

    result = default_keyword_model.classify(texts)
    if all(score <= 0 for score in result.raw_scores.values()):
        return []

    return _recommend_spots(result.vector, body.top_k, db)
