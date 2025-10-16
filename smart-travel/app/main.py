from fastapi import FastAPI, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import select, and_
from .db import SessionLocal, engine, Base
from .models import Poi, Category, PoiCategory
from .schemas import PoiOut, CategoryOut

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Smart Travel POI API (Taichung MVP)")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/health")
def health():
    return {"ok": True}

@app.get("/categories", response_model=list[CategoryOut])
def list_categories(db: Session = Depends(get_db)):
    return db.execute(select(Category)).scalars().all()

@app.get("/pois", response_model=list[PoiOut])
def search_pois(
    q: str = Query("", description="關鍵字"),
    category_code: str | None = Query(None),
    limit: int = 30,
    db: Session = Depends(get_db),
):
    stmt = select(Poi)
    if q:
        stmt = stmt.where(Poi.name.ilike(f"%{q}%"))
    pois = db.execute(stmt.limit(limit)).scalars().all()

    # 附帶 categories
    out = []
    for p in pois:
        cats = (
            db.query(Category)
            .join(PoiCategory, PoiCategory.category_id == Category.id)
            .filter(PoiCategory.poi_id == p.id)
            .all()
        )
        if category_code and category_code not in [c.code for c in cats]:
            continue
        p_out = PoiOut.model_validate({
            **p.__dict__,
            "categories": cats
        })
        out.append(p_out)
    return out
