from sqlalchemy import select
from sqlalchemy.orm import Session
from ..models import Poi, Category, PoiCategory

DEFAULT_CATEGORIES = {
    "restaurant": "餐廳",
    "cafe": "咖啡館",
    "park": "公園",
    "museum": "博物館/藝文",
    "attraction": "景點",
    "religion": "宗教場所",
    "zoo": "動物園",
    "library": "圖書館",
    "sports": "運動中心",
    "market": "市集/市場",
    "night_market": "夜市",
    "trail": "步道",
    "viewpoint": "觀景點",
}

def ensure_categories(db: Session):
    exists = {c.code: c for c in db.execute(select(Category)).scalars().all()}
    for code, name in DEFAULT_CATEGORIES.items():
        if code not in exists:
            db.add(Category(code=code, name=name))
    db.commit()

def upsert_poi(db: Session, p: dict) -> Poi:
    q = db.execute(select(Poi).where(Poi.source==p["source"], Poi.source_id==p["source_id"]))
    found = q.scalars().first()
    if found:
        # 簡化：更新部分欄位
        found.name = p["name"]
        found.lat = p.get("lat")
        found.lng = p.get("lng")
        found.address = p.get("address")
        found.city = p.get("city") or "台中市"
        found.opening_hours = p.get("opening_hours")
        found.phone = p.get("phone")
        found.website = p.get("website")
        return found
    item = Poi(
        name=p["name"],
        lat=p.get("lat"),
        lng=p.get("lng"),
        address=p.get("address"),
        city=p.get("city") or "台中市",
        source=p["source"],
        source_id=p["source_id"],
        opening_hours=p.get("opening_hours"),
        phone=p.get("phone"),
        website=p.get("website"),
    )
    db.add(item)
    return item

def link_categories(db: Session, poi: Poi, pairs: list[tuple]):
    code_to_cat = {c.code: c for c in db.execute(select(Category)).scalars().all()}
    # 先清空舊的（示範用，實務可做 upsert）
    poi.categories.clear()
    for code, score in pairs[:3]:  # 最多掛 3 個類別
        cat = code_to_cat.get(code)
        if not cat:
            continue
        db.add(PoiCategory(poi_id=poi.id, category_id=cat.id, score=score))

def load_all(db: Session, records: list[dict]):
    ensure_categories(db)
    for p in records:
        poi = upsert_poi(db, p)
        db.flush()  # 取得 poi.id
        link_categories(db, poi, p.get("categories", []))
    db.commit()
