from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pandas as pd

from .io_utils import normalize_string_columns, validate_key_columns


@dataclass(slots=True)
class DiffResult:
    old_count: int
    new_count: int
    added: pd.DataFrame
    removed: pd.DataFrame
    changed: pd.DataFrame
    unchanged: pd.DataFrame
    field_changes: list[dict[str, Any]]

    def summary(self) -> dict[str, int]:
        return {
            "old_count": self.old_count,
            "new_count": self.new_count,
            "added_count": len(self.added),
            "removed_count": len(self.removed),
            "changed_count": len(self.changed),
            "unchanged_count": len(self.unchanged),
        }


def compare_csv_frames(old_df: pd.DataFrame, new_df: pd.DataFrame, keys: list[str]) -> DiffResult:
    validate_key_columns(old_df, keys)
    validate_key_columns(new_df, keys)

    old_df = normalize_string_columns(old_df)
    new_df = normalize_string_columns(new_df)

    old_df = old_df.copy()
    new_df = new_df.copy()

    old_df["_row_key"] = old_df[keys].astype(str).agg("||".join, axis=1)
    new_df["_row_key"] = new_df[keys].astype(str).agg("||".join, axis=1)

    if old_df["_row_key"].duplicated().any():
        duplicates = old_df.loc[old_df["_row_key"].duplicated(), "_row_key"].tolist()
        raise ValueError(f"Duplicate keys detected in old file: {duplicates}")

    if new_df["_row_key"].duplicated().any():
        duplicates = new_df.loc[new_df["_row_key"].duplicated(), "_row_key"].tolist()
        raise ValueError(f"Duplicate keys detected in new file: {duplicates}")

    old_indexed = old_df.set_index("_row_key", drop=False)
    new_indexed = new_df.set_index("_row_key", drop=False)

    old_keys = set(old_indexed.index)
    new_keys = set(new_indexed.index)

    added_keys = sorted(new_keys - old_keys)
    removed_keys = sorted(old_keys - new_keys)
    common_keys = sorted(old_keys & new_keys)

    added = new_indexed.loc[added_keys].drop(columns=["_row_key"]) if added_keys else pd.DataFrame(columns=new_df.columns.drop("_row_key"))
    removed = old_indexed.loc[removed_keys].drop(columns=["_row_key"]) if removed_keys else pd.DataFrame(columns=old_df.columns.drop("_row_key"))

    changed_rows: list[dict[str, Any]] = []
    unchanged_rows: list[dict[str, Any]] = []
    field_changes: list[dict[str, Any]] = []

    comparable_columns = [c for c in old_df.columns if c != "_row_key"]

    for row_key in common_keys:
        old_row = old_indexed.loc[row_key]
        new_row = new_indexed.loc[row_key]

        row_changed = False
        row_diff: dict[str, Any] = {"row_key": row_key}

        for col in comparable_columns:
            old_value = old_row.get(col)
            new_value = new_row.get(col)
            if pd.isna(old_value) and pd.isna(new_value):
                continue
            if str(old_value) != str(new_value):
                row_changed = True
                field_changes.append(
                    {
                        "row_key": row_key,
                        "column": col,
                        "old_value": None if pd.isna(old_value) else old_value,
                        "new_value": None if pd.isna(new_value) else new_value,
                    }
                )
                row_diff[f"old_{col}"] = old_value
                row_diff[f"new_{col}"] = new_value

        if row_changed:
            changed_rows.append(row_diff)
        else:
            unchanged_rows.append(new_row.drop(labels=["_row_key"]).to_dict())

    changed = pd.DataFrame(changed_rows)
    unchanged = pd.DataFrame(unchanged_rows)

    return DiffResult(
        old_count=len(old_df),
        new_count=len(new_df),
        added=added.reset_index(drop=True),
        removed=removed.reset_index(drop=True),
        changed=changed.reset_index(drop=True),
        unchanged=unchanged.reset_index(drop=True),
        field_changes=field_changes,
    )
