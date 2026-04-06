from __future__ import annotations

import argparse
from pathlib import Path

from .diff_engine import compare_csv_frames
from .io_utils import read_csv, write_csv, write_json


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Compare two CSV files.")
    parser.add_argument("old_csv", type=Path, help="Path to the original CSV file.")
    parser.add_argument("new_csv", type=Path, help="Path to the updated CSV file.")
    parser.add_argument("--keys", nargs="+", required=True, help="One or more key columns.")
    parser.add_argument("--json-out", type=Path, help="Optional path for JSON report.")
    parser.add_argument("--csv-out", type=Path, help="Optional path for changed rows CSV.")
    return parser


def main() -> None:
    args = build_parser().parse_args()

    old_df = read_csv(args.old_csv)
    new_df = read_csv(args.new_csv)

    result = compare_csv_frames(old_df, new_df, args.keys)
    summary = result.summary()

    print(f"Rows in old file: {summary['old_count']}")
    print(f"Rows in new file: {summary['new_count']}")
    print(f"Added rows: {summary['added_count']}")
    print(f"Removed rows: {summary['removed_count']}")
    print(f"Changed rows: {summary['changed_count']}")
    print(f"Unchanged rows: {summary['unchanged_count']}")

    if args.json_out:
        payload = {
            "summary": summary,
            "field_changes": result.field_changes,
            "added_rows": result.added.to_dict(orient="records"),
            "removed_rows": result.removed.to_dict(orient="records"),
            "changed_rows": result.changed.to_dict(orient="records"),
        }
        write_json(args.json_out, payload)
        print(f"JSON report written to: {args.json_out}")

    if args.csv_out:
        write_csv(args.csv_out, result.changed)
        print(f"Changed rows CSV written to: {args.csv_out}")


if __name__ == "__main__":
    main()
