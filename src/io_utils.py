from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable

import pandas as pd


def read_csv(path: str | Path) -> pd.DataFrame:
    return pd.read_csv(path)


def ensure_parent(path: str | Path) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)


def write_json(path: str | Path, payload: dict) -> None:
    ensure_parent(path)
    Path(path).write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")


def write_csv(path: str | Path, frame: pd.DataFrame) -> None:
    ensure_parent(path)
    frame.to_csv(path, index=False)


def normalize_string_columns(frame: pd.DataFrame) -> pd.DataFrame:
    result = frame.copy()
    for col in result.columns:
        if pd.api.types.is_object_dtype(result[col]):
            result[col] = result[col].fillna("").astype(str).str.strip()
    return result


def validate_key_columns(frame: pd.DataFrame, keys: Iterable[str]) -> None:
    missing = [key for key in keys if key not in frame.columns]
    if missing:
        raise ValueError(f"Missing key columns: {missing}")
