from rapidfuzz import fuzz
from typing import List, Dict, Any
from ..classifier import category_pairs_for_poi

def normalize_name(name: str) -> str:
    return (name or "").strip().lower()

def is_duplicate(a: Dict[str, Any], b: Dict[str, Any]) -> bool:
    # 名稱相似 + 座標接近（~100m 內），你也可改更嚴格
    name_sim = fuzz.token_sort_ratio(normalize_name(a["name"]), normalize_name(b["name"]))
    if name_sim < 90:
        return False
    if a.get("lat") and b.get("lat"):
        dlat = abs(a["lat"] - b["lat"])
        dlng = abs(a["lng"] - b["lng"])
        return (dlat < 0.001 and dlng < 0.001)  # 約 100m
    return False

def deduplicate(pois: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    unique = []
    for p in pois:
        dup = False
        for u in unique:
            if is_duplicate(p, u):
                dup = True
                break
        if not dup:
            unique.append(p)
    return unique

def classify(p: Dict[str, Any]) -> List[tuple]:
    return category_pairs_for_poi(p.get("name", ""), p.get("osm_tags") or {})

def transform_all(osm_pois: List[Dict[str, Any]], od_pois: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    merged = []
    merged.extend(osm_pois)
    merged.extend(od_pois)
    merged = deduplicate(merged)
    for p in merged:
        p["categories"] = classify(p)  # [(code, score), ...]
    return merged
