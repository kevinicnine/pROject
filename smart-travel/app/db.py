import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv

# 載入 .env
load_dotenv()

# 預設用 SQLite
DB_URL = os.getenv("DB_URL", "sqlite:///./poi.db")

# SQLite 需要額外參數
connect_args = {"check_same_thread": False} if DB_URL.startswith("sqlite") else {}

# 建立 Engine
engine = create_engine(DB_URL, echo=False, future=True, connect_args=connect_args)

# 建立 SessionLocal，專門用來開 DB session
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False, future=True)

# Base 提供 ORM 繼承
Base = declarative_base()
# 檔案頂部應已有 SessionLocal, engine 等
from sqlalchemy import text

def get_etl_status(db, top_n: int = 10):
    # 直接寫 SQL（最快）
    total_poi = db.execute(text("SELECT COUNT(*) FROM poi")).scalar() or 0
    total_categories = db.execute(text("SELECT COUNT(*) FROM category")).scalar() or 0
    poi_category_links = db.execute(text("SELECT COUNT(*) FROM poi_category")).scalar() or 0

    by_source = [
        (row[0] or "", int(row[1]))
        for row in db.execute(text("SELECT source, COUNT(*) FROM poi GROUP BY source ORDER BY COUNT(*) DESC"))
    ]

    by_category_top = [
        (row[0], int(row[1]))
        for row in db.execute(text("""
            SELECT c.name, COUNT(*) AS cnt
            FROM poi_category pc
            JOIN category c ON c.id = pc.category_id
            GROUP BY c.name
            ORDER BY cnt DESC
            LIMIT :n
        """), {"n": top_n})
    ]

    return {
        "total_poi": int(total_poi),
        "total_categories": int(total_categories),
        "poi_category_links": int(poi_category_links),
        "by_source": by_source,
        "by_category_top": by_category_top,
    }
