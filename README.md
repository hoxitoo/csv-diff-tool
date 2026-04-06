# CSV Diff Tool

A clean command-line tool to compare two CSV files and generate a structured report of:

- added rows
- removed rows
- changed rows
- unchanged rows
- column-level field changes

## Why this project is useful

Analysts, operations teams, and developers often need to compare exports from different dates and understand exactly what changed.  
This tool turns that workflow into a reproducible script instead of a manual spreadsheet task.

## Features

- compare by one or more key columns
- normalize whitespace before comparing
- generate console summary
- export detailed JSON report
- export changed rows as CSV
- safe handling of duplicates

## Project structure

```text
csv-diff-tool/
├── examples/
├── src/
│   ├── __init__.py
│   ├── diff_engine.py
│   ├── io_utils.py
│   └── main.py
├── tests/
├── .gitignore
├── pyproject.toml
├── README.md
└── requirements.txt
```

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
python -m src.main examples/old.csv examples/new.csv --keys id --json-out reports/diff_report.json --csv-out reports/changed_rows.csv
```

Or after installation:

```bash
csv-diff examples/old.csv examples/new.csv --keys id
```

## Example output

```text
Rows in old file: 4
Rows in new file: 4
Added rows: 1
Removed rows: 1
Changed rows: 2
Unchanged rows: 1
```

## Testing

```bash
pytest
```

## Ideas for future improvements

- HTML diff report
- fuzzy key matching
- Excel support
- colored terminal output
