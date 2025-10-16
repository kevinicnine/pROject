from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Iterable

import pandas as pd

# 將 smart-travel-api 加入匯入路徑，方便直接使用 app 內的模組
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.keyword_model import default_keyword_model  # noqa: E402


def _collect_texts(row: pd.Series, columns: Iterable[str]) -> list[str]:
    texts: list[str] = []
    for col in columns:
        if col not in row:
            continue
        val = row[col]
        if pd.isna(val):
            continue
        s = str(val).strip()
        if s:
            texts.append(s)
    return texts


def load_dataframe(input_path: Path, encoding: str = "utf-8-sig") -> pd.DataFrame:
    if input_path.suffix.lower() in {".xlsx", ".xls"}:
        return pd.read_excel(input_path)
    return pd.read_csv(input_path, encoding=encoding)


def classify_file(input_path: Path, output_path: Path, encoding: str = "utf-8-sig") -> None:
    df = load_dataframe(input_path, encoding=encoding)

    # 嘗試推測向量欄位順序
    sample = default_keyword_model.classify(["sample"])
    features = list(sample.vector.keys())

    # 常見可用的文字欄位，若缺少將自動忽略
    candidate_cols = [
        "名稱",
        "簡介說明",
        "旅遊叮嚀",
        "地址",
        "鄉鎮",
        "門票/收費",
    ]

    def compute(row: pd.Series) -> pd.Series:
        texts = _collect_texts(row, candidate_cols)
        if not texts:
            result = default_keyword_model.classify([])
        else:
            result = default_keyword_model.classify(texts)

        data: dict[str, object] = {}
        for feat in features:
            data[f"vector_{feat}"] = result.vector.get(feat, 0.0)
            data[f"raw_{feat}"] = result.raw_scores.get(feat, 0.0)

        matched = {
            feat: result.matched_keywords.get(feat, [])
            for feat in features
            if result.matched_keywords.get(feat)
        }
        data["matched_keywords"] = json.dumps(matched, ensure_ascii=False)
        return pd.Series(data)

    classified = df.apply(compute, axis=1)
    output_df = pd.concat([df, classified], axis=1)
    output_df.to_csv(output_path, index=False, encoding="utf-8-sig")

    print(f"Processed {len(df)} rows.")
    print("Saved classification to:", output_path)


def main() -> None:
    parser = argparse.ArgumentParser(description="Classify POI data into keyword vectors.")
    parser.add_argument(
        "-i",
        "--input",
        type=Path,
        default=ROOT.parent / "data" / "85008景點.csv",
        help="Path to input CSV/Excel file (default: data/85008景點.csv)",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        help="Path to output CSV file (default: <input>_classified.csv)",
    )
    parser.add_argument(
        "--encoding",
        type=str,
        default="utf-8-sig",
        help="File encoding for reading CSV input (default: utf-8-sig)",
    )
    args = parser.parse_args()

    input_path = args.input
    if not input_path.exists():
        parser.error(f"Input file not found: {input_path}")

    output_path = args.output
    if output_path is None:
        output_path = input_path.with_name(f"{input_path.stem}_classified.csv")

    classify_file(input_path, output_path, encoding=args.encoding)


if __name__ == "__main__":
    main()
