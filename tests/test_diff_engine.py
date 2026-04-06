import pandas as pd

from src.diff_engine import compare_csv_frames


def test_compare_csv_frames_detects_changes() -> None:
    old_df = pd.DataFrame(
        [
            {"id": 1, "name": "Alpha", "price": 10},
            {"id": 2, "name": "Beta", "price": 20},
        ]
    )
    new_df = pd.DataFrame(
        [
            {"id": 1, "name": "Alpha", "price": 10},
            {"id": 2, "name": "Beta", "price": 25},
            {"id": 3, "name": "Gamma", "price": 30},
        ]
    )

    result = compare_csv_frames(old_df, new_df, ["id"])

    assert result.summary()["added_count"] == 1
    assert result.summary()["removed_count"] == 0
    assert result.summary()["changed_count"] == 1
    assert result.summary()["unchanged_count"] == 1
    assert result.field_changes[0]["column"] == "price"
