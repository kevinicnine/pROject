from __future__ import annotations

import argparse
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List

import pandas as pd
from rapidfuzz import fuzz

import sys
import os

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.keyword_model import default_keyword_model  # noqa: E402

FEATURES: List[str] = list(default_keyword_model.classify(["sample"]).vector.keys())

DEFAULT_DATA_PATH = (ROOT / ".." / "smart-travel" / "data" / "85008景點.csv").resolve()


@dataclass
class PoiEntry:
    name: str
    texts: List[str]
    vector: List[float]

    @property
    def combined_text(self) -> str:
        return " ".join(self.texts)

    @property
    def has_vector(self) -> bool:
        return any(v > 0 for v in self.vector)


def column_to_index(column: str) -> int:
    column = column.strip().upper()
    if not column.isalpha():
        raise ValueError(f"Column must be alphabetic like 'B', got {column!r}")
    idx = 0
    for ch in column:
        idx = idx * 26 + (ord(ch) - ord("A") + 1)
    return idx - 1


def load_dataframe(path: Path, encoding: str) -> pd.DataFrame:
    if path.suffix.lower() in {".xlsx", ".xls"}:
        return pd.read_excel(path)
    return pd.read_csv(path, encoding=encoding, encoding_errors="ignore")


def collect_texts(row: pd.Series, indices: Iterable[int]) -> List[str]:
    texts: List[str] = []
    for idx in indices:
        if idx < 0 or idx >= len(row):
            continue
        value = row.iloc[idx]
        if value is None:
            continue
        text = str(value).strip()
        if not text or text == "nan":
            continue
        texts.append(text.replace("\ufffd", ""))
    return texts


def classify_texts(texts: Iterable[str]) -> List[float]:
    result = default_keyword_model.classify(texts)
    return [float(result.vector.get(feat, 0.0)) for feat in FEATURES]


def l2_normalize(vec: List[float]) -> List[float]:
    norm = math.sqrt(sum(v * v for v in vec))
    if norm <= 0:
        return [0.0 for _ in vec]
    return [v / norm for v in vec]


def build_entries(df: pd.DataFrame, name_idx: int, extra_idxs: Iterable[int]) -> List[PoiEntry]:
    entries: List[PoiEntry] = []
    for _, row in df.iterrows():
        texts = collect_texts(row, [name_idx, *extra_idxs])
        if not texts:
            continue
        vector = classify_texts(texts)
        entries.append(PoiEntry(name=texts[0], texts=texts, vector=l2_normalize(vector)))
    return entries


def search(entries: List[PoiEntry], query: str, top_k: int) -> List[tuple[PoiEntry, float, float]]:
    if not entries:
        return []

    query_vector = classify_texts([query])
    query_norm = l2_normalize(query_vector)
    has_query_vector = any(query_vector)

    results: List[tuple[PoiEntry, float, float]] = []
    for entry in entries:
        cosine = 0.0
        if has_query_vector and entry.has_vector:
            cosine = sum(a * b for a, b in zip(query_norm, entry.vector))
        fuzzy_score = fuzz.token_set_ratio(query, entry.combined_text) / 100.0
        combined = max(cosine, fuzzy_score)
        if combined > 0:
            results.append((entry, combined, fuzzy_score))

    results.sort(key=lambda item: item[1], reverse=True)
    return results[:top_k]

def ensure_utf8_console() -> None:
    if os.name != "nt":
        return
    try:
        import ctypes  # type: ignore

        ctypes.windll.kernel32.SetConsoleOutputCP(65001)
        ctypes.windll.kernel32.SetConsoleCP(65001)
    except Exception:
        pass
    try:
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8")
        if hasattr(sys.stderr, "reconfigure"):
            sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass
    os.environ.setdefault("PYTHONIOENCODING", "utf-8")


def main() -> None:
    ensure_utf8_console()
    if os.name == "nt":
        current_enc = (getattr(sys.stdout, "encoding", None) or "").lower()
        if "utf" not in current_enc:
            print(
                "[WARN] 目前主控台編碼非 UTF-8，可能仍出現亂碼。請在 PowerShell 執行 "
                "`chcp 65001; [Console]::OutputEncoding = [System.Text.Encoding]::UTF8` 後再重試。",
                file=sys.stderr,
            )
    parser = argparse.ArgumentParser(
        description="Keyword search against POI names/descriptions from Excel/CSV."
    )
    parser.add_argument(
        "-i",
        "--input",
        type=Path,
        default=DEFAULT_DATA_PATH,
        help=f"Input Excel/CSV path (default: {DEFAULT_DATA_PATH})",
    )
    parser.add_argument(
        "-q",
        "--query",
        required=True,
        help="Keyword string to search, e.g., '夜市 美食'.",
    )
    parser.add_argument(
        "-c",
        "--column",
        type=str,
        default="B",
        help="Column letter containing the POI name (default: B).",
    )
    parser.add_argument(
        "--extra-columns",
        type=str,
        default="C",
        help="Comma separated column letters used as extra texts (default: C).",
    )
    parser.add_argument(
        "-k",
        "--top-k",
        type=int,
        default=5,
        help="Number of results to display (default: 5).",
    )
    parser.add_argument(
        "--encoding",
        type=str,
        default="utf-8-sig",
        help="Encoding for CSV input (default: utf-8-sig).",
    )
    args = parser.parse_args()

    df = load_dataframe(args.input, encoding=args.encoding)
    name_idx = column_to_index(args.column)
    extra_idxs = [column_to_index(col.strip()) for col in args.extra_columns.split(",") if col.strip()]

    entries = build_entries(df, name_idx, extra_idxs)
    if not entries:
        print("No entries found in given file.")
        return

    results = search(entries, args.query, args.top_k)
    if not results:
        print("No matches for query:", args.query)
        return

    print(f"Query: {args.query}")
    for rank, (entry, combined, fuzzy_score) in enumerate(results, start=1):
        preview = entry.combined_text[:80].replace("\n", " ")
        print(
            f"{rank}. {entry.name} | score={combined:.3f} "
            f"(cos/fuzzy max) | fuzzy={fuzzy_score:.3f} | text={preview}"
        )


if __name__ == "__main__":
    main()
