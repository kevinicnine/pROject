# app/etl/sources_osm.py
import os
import httpx

OVERPASS_URL = os.getenv("OVERPASS_URL", "https://overpass-api.de/api/interpreter")

# Taichung area + 常見旅遊/餐飲/公園等
OVERPASS_QUERY = r"""
[out:json][timeout:25];
area["name"="Taichung"][admin_level=6]->.searchArea;
(
  node["tourism"~"museum|attraction"](area.searchArea);
  node["amenity"~"cafe|restaurant|fast_food|bar"](area.searchArea);
  node["leisure"="park"](area.searchArea);
  node["shop"="convenience"](area.searchArea);
  node["market"="yes"](area.searchArea);
);
out body;
"""

async def fetch_osm() -> list[dict]:
    """呼叫 Overpass 取得台中常見景點/店家；轉成標準欄位"""
    try:
        async with httpx.AsyncClient(timeout=60) as client:
            r = await client.post(OVERPASS_URL, data={"data": OVERPASS_QUERY})
            r.raise_for_status()
            data = r.json()
    except Exception as e:
        print("[fetch_osm] Overpass error:", e)
        return []

    pois: list[dict] = []
    for el in data.get("elements", []):
        tags = el.get("tags", {}) or {}
        name = tags.get("name") or tags.get("name:zh") or tags.get("name:en")
        lat, lon = el.get("lat"), el.get("lon")
        if not name or lat is None or lon is None:
            continue
        pois.append({
            "name": name,
            "lat": float(lat),
            "lng": float(lon),
            "address": tags.get("addr:full") or "",
            "city": "台中市",
            "source": "osm",
            "source_id": str(el.get("id")),
            "raw": tags,
        })
    return pois
