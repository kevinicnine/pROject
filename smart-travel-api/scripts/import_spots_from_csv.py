"""
將 smart-travel 的分類後 CSV 匯入 smart_travel.db。

預設會讀取 smart-travel/data/85008景點_classified.csv，可透過 --csv 指定其他檔案。
CSV 需包含：
    - 名稱欄位（例如：名稱、name）
    - 城市/縣市欄位（可選）
    - 關鍵字向量欄位：vector_<category_code>
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path
from typing import Dict, Iterable, List

from sqlalchemy.orm import Session

from app import models
from app.db import SessionLocal, init_db
from app.keyword_model import default_keyword_model


FEATURES = list(default_keyword_model.classify(["sample"]).vector.keys())
VECTOR_FIELDS: Dict[str, str] = {feature: f"vector_{feature}" for feature in FEATURES}
CATEGORY_THRESHOLD = 0.2

NAME_FIELDS = ["名稱", "景點名稱", "name", "title"]
CITY_FIELDS = ["城市", "縣市", "city", "地區"]


def _to_float(value: str | None) -> float:
    if value in (None, ""):
        return 0.0
    try:
        return float(value)
    except ValueError:
        return 0.0


def ensure_categories(db: Session) -> Dict[str, models.Category]:
    categories: Dict[str, models.Category] = {}
    for name in FEATURES:
        obj = db.query(models.Category).filter_by(name=name).first()
        if not obj:
            obj = models.Category(name=name)
            db.add(obj)
            db.flush()
        categories[name] = obj
    db.commit()
    return categories


def iter_rows(csv_path: Path) -> Iterable[dict]:
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            yield row


def _pick(row: dict, candidates: List[str]) -> str:
    for key in candidates:
        if key in row and row[key]:
            return str(row[key]).strip()
    return ""


def import_spots(db: Session, csv_path: Path, reset: bool = False) -> int:
    if reset:
        db.query(models.spot_category).delete(synchronize_session=False)
        db.query(models.Spot).delete(synchronize_session=False)
        db.commit()

    category_map = ensure_categories(db)
    total = 0

    for row in iter_rows(csv_path):
        name = _pick(row, NAME_FIELDS)
        if not name:
            continue
        city = _pick(row, CITY_FIELDS)

        vector = {feat: _to_float(row.get(col)) for feat, col in VECTOR_FIELDS.items()}
        max_vector = max(vector.values()) if vector else 0.0
        rating = round(3.6 + min(max_vector, 1.0) * 1.4, 1)

        spot = db.query(models.Spot).filter(models.Spot.name == name).first()
        if not spot:
            spot = models.Spot(name=name, city=city or "未提供", rating=rating, vector=vector)
            db.add(spot)
        else:
            spot.city = city or spot.city
            spot.vector = vector
            spot.rating = rating

        chosen: List[models.Category] = []
        for feature, score in vector.items():
            if score >= CATEGORY_THRESHOLD:
                chosen.append(category_map[feature])
        spot.categories = chosen

        total += 1
        if total % 100 == 0:
            db.commit()

    db.commit()
    return total


def main() -> None:
    parser = argparse.ArgumentParser(description="Import spots into smart_travel.db")
    parser.add_argument(
        "--csv",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "data" / "85008景點_classified.csv",
        help="CSV 檔路徑（預設：data/85008景點_classified.csv）",
    )
    parser.add_argument(
        "--reset",
        action="store_true",
        help="先清空 spots 與 spot_category 再重新匯入",
    )
    args = parser.parse_args()

    csv_path: Path = args.csv
    if not csv_path.exists():
        raise SystemExit(f"找不到 CSV 檔案：{csv_path}")

    init_db()
    db: Session = SessionLocal()
    try:
        count = import_spots(db, csv_path, reset=args.reset)
        print(f"Imported {count} spots into smart_travel.db")
    finally:
        db.close()


if __name__ == "__main__":
    main()
