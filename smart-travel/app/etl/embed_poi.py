# app/etl/embed_poi.py
from sqlalchemy import select
from app.db import SessionLocal
from app.models import Poi, Category, PoiCategory, PoiEmbedding
from app.nn.embedding import encode_texts, np_to_blob

def _build_poi_texts(db, pois: list[Poi]) -> list[str]:
    """把每個 POI 組成更語意化的描述：名稱 + 分類 + 城市 + 地址"""
    # 一次把 poi -> [category_name, ...] 建成 map
    rows = db.execute(
        select(PoiCategory.poi_id, Category.name)
        .join(Category, Category.id == PoiCategory.category_id)
    ).all()
    cat_map: dict[int, list[str]] = {}
    for pid, cname in rows:
        cat_map.setdefault(pid, []).append(cname)

    texts = []
    for p in pois:
        cat_names = "、".join(cat_map.get(p.id, [])) or "未分類"
        parts = [p.name]
        parts.append(f"分類：{cat_names}")
        if p.city:
            parts.append(f"城市：{p.city}")
        if p.address:
            parts.append(f"地址：{p.address}")
        # 也可加入來源資訊（提供模型更多語境）
        if p.source:
            parts.append(f"來源：{p.source}")
        texts.append("，".join(parts))
    return texts

def build_embeddings(batch_size: int = 256):
    with SessionLocal() as db:
        pois = db.execute(select(Poi).order_by(Poi.id)).scalars().all()
        texts = _build_poi_texts(db, pois)

        for i in range(0, len(pois), batch_size):
            chunk_pois = pois[i:i+batch_size]
            chunk_texts = texts[i:i+batch_size]
            embs = encode_texts(chunk_texts)  # (n, d) numpy array

            for poi, vec in zip(chunk_pois, embs):
                row = db.get(PoiEmbedding, poi.id)
                if row is None:
                    row = PoiEmbedding(poi_id=poi.id, vector=np_to_blob(vec))
                    db.add(row)
                else:
                    row.vector = np_to_blob(vec)
            db.commit()
            print(f"embedded {i + len(chunk_pois)}/{len(pois)}")

if __name__ == "__main__":
    build_embeddings()
