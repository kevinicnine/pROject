import asyncio
import os
import sqlite3
import pathlib

from app.db import SessionLocal
from app.etl.sources_osm import fetch_osm
from app.etl.sources_taichung import fetch_taichung_od
from app.etl.transform import transform_all
from app.etl.load import load_all

def reset_db():
    schema_file = pathlib.Path("sql/schema.sql")
    db_file = pathlib.Path("poi.db")

    if db_file.exists():
        os.remove(db_file)
        print("🗑️ 已刪除舊的 poi.db")

    if schema_file.exists():
        with sqlite3.connect(db_file) as conn:
            sql = schema_file.read_text(encoding="utf-8")
            conn.executescript(sql)
        print("✅ 新的資料庫已建立：", db_file)
    else:
        print("⚠️ 找不到 sql/schema.sql，改由 ORM 自動建立")

async def run_etl():
    print("📥 Fetching OSM...")
    osm = await fetch_osm()
    print("   OSM:", len(osm))

    print("📥 Fetching Taichung OpenData...")
    od = await fetch_taichung_od()
    print("   OpenData:", len(od))

    print("⚙️ Transform & classify...")
    records = transform_all(osm, od)
    print("   Merged after dedup:", len(records))

    with SessionLocal() as db:
        load_all(db, records)
    print("✅ Loaded into DB.")

if __name__ == "__main__":
    reset_db()
    asyncio.run(run_etl())
