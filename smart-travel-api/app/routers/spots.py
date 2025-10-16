from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_
from ..db import SessionLocal
from .. import models, schemas
from ..keyword_model import default_keyword_model

router = APIRouter(prefix="/spots", tags=["spots"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/search", response_model=list[schemas.SpotOut])
def search(q: str = Query("", description="關鍵字，可搜城市或景點名稱"),
           db: Session = Depends(get_db)):

    q = q.strip()
    if not q:
        return []  # 沒給關鍵字就回空，避免全表掃描（你也可改成回全部）

    qs = (
        db.query(models.Spot)
        .filter(
            or_(
                models.Spot.name.contains(q),   # 景點名稱包含
                models.Spot.city.contains(q),   # 城市包含（⚠ 中文關鍵）
            )
        )
        .order_by(models.Spot.rating.desc())
        .all()
    )

    return [
        schemas.SpotOut(
            id=s.id,
            name=s.name,
            city=s.city,
            rating=s.rating,
            categories=[c.name for c in s.categories],
        )
        for s in qs
    ]

@router.post("/vectorize", response_model=schemas.SpotKeywordVectorOut)
def vectorize(body: schemas.SpotKeywordVectorIn):
    texts: list[str | None] = [body.name, body.description, body.city]
    if body.tags:
        texts.extend(body.tags)
    if body.extra_texts:
        texts.extend(body.extra_texts)
    result = default_keyword_model.classify(texts)
    return {
        "vector": result.vector,
        "raw_scores": result.raw_scores,
        "matched_keywords": result.matched_keywords,
    }
