
from __future__ import annotations
import io
import numpy as np
from sentence_transformers import SentenceTransformer

_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"  # 384-dim

_model_cache: SentenceTransformer | None = None

def get_model() -> SentenceTransformer:
    global _model_cache
    if _model_cache is None:
        _model_cache = SentenceTransformer(_MODEL_NAME)
    return _model_cache

def encode_texts(texts: list[str]) -> np.ndarray:
    model = get_model()
    emb = model.encode(texts, normalize_embeddings=True)  # L2-normalize
    return emb.astype(np.float32)

def np_to_blob(a: np.ndarray) -> bytes:
    bio = io.BytesIO()
    np.save(bio, a)
    return bio.getvalue()

def blob_to_np(b: bytes) -> np.ndarray:
    bio = io.BytesIO(b)
    bio.seek(0)
    return np.load(bio, allow_pickle=False)

