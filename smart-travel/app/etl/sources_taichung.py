# app/etl/sources_taichung.py
import os
import httpx

TAICHUNG_OD_URL = os.getenv("TAICHUNG_OD_URL", "https://opendata.taichung.gov.tw/api/v1/TravelAttractions")
TAICHUNG_OD_APIKEY = os.getenv("TAICHUNG_OD_APIKEY", "")

async def fetch_taichung_od() -> list[dict]:
    """呼叫台中市觀光開放資料；轉成標準欄位"""
    headers = {}
    params = {}
    if TAICHUNG_OD_APIKEY:
        headers["accept"] = "application/json"
        headers["apikey"] = TAICHUNG_OD_APIKEY  # 若平台需要

    try:
        async with httpx.AsyncClient(timeout=60) as client:
            r = await client.get(TAICHUNG_OD_URL, headers=headers, params=params)
            r.raise_for_status()
            data = r.json()
    except Exception as e:
        print("[fetch_taichung_od] OpenData error:", e)
        return []

    items = data if isinstance(data, list) else data.get("data") or data.get("result") or []
    pois: list[dict] = []
    for it in items:
        # 盡量容錯不同欄位名稱
        name = it.get("Name") or it.get("name") or it.get("title")
        lat = it.get("Latitude") or it.get("lat") or it.get("LatitudeWGS84")
        lng = it.get("Longitude") or it.get("lng") or it.get("LongitudeWGS84")
        addr = it.get("Add") or it.get("address") or it.get("Address")
        if not name or lat in (None, "") or lng in (None, ""):
            continue
        try:
            lat = float(lat); lng = float(lng)
        except Exception:
            continue
        pois.append({
            "name": name,
            "lat": lat,
            "lng": lng,
            "address": addr or "",
            "city": "台中市",
            "source": "taichung_od",
            "source_id": str(it.get("Id") or it.get("id") or it.get("_id") or name),
            "raw": it,
        })
    return pois
