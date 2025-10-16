from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Iterable, List

import pandas as pd

import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.keyword_model import default_keyword_model  # noqa: E402
from app.db import SessionLocal  # noqa: E402
from app.routers.recommend import _recommend_spots  # noqa: E402
from app.seed import run as seed_sample_data  # noqa: E402


FEATURES: List[str] = list(default_keyword_model.classify(["sample"]).vector.keys())


def column_to_index(column: str) -> int:
    column = column.strip().upper()
    if not column.isalpha():
        raise ValueError(f"Column must be alphabetic like 'B' or 'C', got {column!r}")
    index = 0
    for char in column:
        index = index * 26 + (ord(char) - ord("A") + 1)
    return index - 1


def load_dataframe(path: Path, encoding: str = "utf-8-sig") -> pd.DataFrame:
    if path.suffix.lower() in {".xlsx", ".xls"}:
        return pd.read_excel(path)
    return pd.read_csv(path, encoding=encoding, encoding_errors="ignore")


def collect_texts(row: pd.Series, indices: Iterable[int]) -> List[str]:
    texts: List[str] = []
    for idx in indices:
        if idx >= len(row):
            continue
        value = row.iloc[idx]
        if isinstance(value, float) and math.isnan(value):
            continue
        text = str(value).strip()
        if text and text != "nan":
            texts.append(text.replace("\ufffd", ""))
    return texts


def summarize_results(spots: list, limit: int) -> str:
    pieces = []
    for rank, spot in enumerate(spots[:limit], start=1):
        name = getattr(spot, "name", None)
        similarity = getattr(spot, "similarity", None)
        if name is None:
            name = spot.get("name") if isinstance(spot, dict) else ""
        if similarity is None and isinstance(spot, dict):
            similarity = spot.get("similarity")
        pieces.append(f"{rank}. {name} (score={similarity})")
    return "; ".join(pieces)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Batch keyword recommendation using POI names from spreadsheet."
    )
    parser.add_argument(
        "-i",
        "--input",
        type=Path,
        default=ROOT.parent / "data" / "85008景點.csv",
        help="Input CSV/Excel path (default: data/85008景點.csv)",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        help="Output CSV path (default: <input>_recommendations.csv)",
    )
    parser.add_argument(
        "-c",
        "--column",
        type=str,
        default="B",
        help="Column letter containing the POI name/keywords (default: B)",
    )
    parser.add_argument(
        "--extra-columns",
        type=str,
        default="C",
        help="Comma separated column letters to include as extra text (default: C)",
    )
    parser.add_argument(
        "-k",
        "--top-k",
        type=int,
        default=5,
        help="Top K recommendations to keep for each keyword (default: 5)",
    )
    parser.add_argument(
        "--encoding",
        type=str,
        default="utf-8-sig",
        help="Encoding for CSV input (default: utf-8-sig)",
    )
    args = parser.parse_args()

    df = load_dataframe(args.input, encoding=args.encoding)
    seed_sample_data()

    main_idx = column_to_index(args.column)
    extra_idxs = []
    if args.extra_columns:
        for col in args.extra_columns.split(","):
            col = col.strip()
            if not col:
                continue
            extra_idxs.append(column_to_index(col))

    session = SessionLocal()
    records = []
    try:
        for row_idx, row in df.iterrows():
            texts = collect_texts(row, [main_idx] + extra_idxs)
            if not texts:
                continue

            classification = default_keyword_model.classify(texts)
            vector = classification.vector
            raw_scores = classification.raw_scores
            matched = classification.matched_keywords

            if all(score <= 0 for score in raw_scores.values()):
                top_spots = []
            else:
                top_spots = _recommend_spots(vector, args.top_k, session)

            record = {
                "row_index": row_idx,
                "input_text": texts[0],
                "combined_texts": json.dumps(texts, ensure_ascii=False),
                "matched_keywords": json.dumps(matched, ensure_ascii=False),
                "top_recommendations": summarize_results(top_spots, args.top_k),
            }
            for feature in FEATURES:
                record[f"vector_{feature}"] = vector.get(feature, 0.0)
                record[f"raw_{feature}"] = raw_scores.get(feature, 0.0)

            records.append(record)
    finally:
        session.close()

    output_path = (
        args.output
        if args.output is not None
        else args.input.with_name(f"{args.input.stem}_recommendations.csv")
    )
    pd.DataFrame(records).to_csv(output_path, index=False, encoding="utf-8-sig")
    print(f"Processed {len(records)} rows.")
    print("Saved recommendations to:", output_path)


if __name__ == "__main__":
    main()
