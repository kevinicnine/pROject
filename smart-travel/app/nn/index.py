# app/nn/index.py
import numpy as np
from sqlalchemy import select
from app.models import Poi, Category, PoiCategory, PoiEmbedding

def blob_to_np(b: bytes) -> np.ndarray:
    """把 BLOB 轉回 numpy 向量"""
    return np.frombuffer(b, dtype=np.float32)

def _l2_norm(x: np.ndarray) -> np.ndarray:
    n = np.linalg.norm(x)
    return x if n == 0 else x / n

def build_query_vector_from_categories(db, codes: list[str]) -> np.ndarray | None:
    """
    從多個分類代碼合成查詢向量：
    1) 取出該類別下的所有 poi 向量
    2) 每個向量 normalize
    3) 平均
    4) 再 normalize
    """
    if not codes:
        return None

    stmt = (
        select(PoiEmbedding.vec)
        .join(Poi, PoiEmbedding.poi_id == Poi.id)
        .join(PoiCategory, PoiCategory.poi_id == Poi.id)
        .join(Category, Category.id == PoiCategory.category_id)
        .where(Category.code.in_(codes))
    )
    rows = db.execute(stmt).all()
    if not rows:
        return None

    vecs = []
    for (blob,) in rows:
        v = blob_to_np(blob)
        vecs.append(_l2_norm(v))
    q = np.mean(vecs, axis=0)
    return _l2_norm(q)

def fetch_all_vectors(db):
    rows = db.execute(select(PoiEmbedding.poi_id, PoiEmbedding.vec)).all()
    ids, vecs = [], []
    for poi_id, blob in rows:
        ids.append(poi_id)
        vecs.append(blob_to_np(blob))
    return np.array(ids, dtype=np.int64), np.vstack(vecs)

def topk_by_cosine(qvec: np.ndarray, ids: np.ndarray, mat: np.ndarray, k: int = 10):
    q = qvec / (np.linalg.norm(qvec) + 1e-12)
    M = mat / (np.linalg.norm(mat, axis=1, keepdims=True) + 1e-12)
    scores = M @ q
    idx = np.argpartition(-scores, kth=min(k, len(scores)-1))[:k]
    idx = idx[np.argsort(-scores[idx])]
    return [(int(ids[i]), float(scores[i])) for i in idx]
