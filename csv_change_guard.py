"""Compare a CSV export with its proposed replacement."""
import argparse
import csv
import json
from pathlib import Path


def read_table(path, key):
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        try:
            headers = next(reader, None)
            if not headers or any(not name.strip() for name in headers):
                raise ValueError("missing or blank column header")
            if len(set(headers)) != len(headers):
                raise ValueError("duplicate column header")
            if key not in headers:
                raise ValueError("key column not found")
            key_index = headers.index(key)
            rows = {}
            for row in reader:
                if len(row) != len(headers):
                    raise ValueError("row width does not match header")
                row_id = row[key_index]
                if not row_id.strip():
                    raise ValueError("blank row ID")
                if row_id in rows:
                    raise ValueError("duplicate row ID")
                rows[row_id] = dict(zip(headers, row))
        except (csv.Error, ValueError) as error:
            raise ValueError(f"line {reader.line_num}: {error}") from error
    return headers, rows


def compare(baseline, candidate):
    old_columns, old_rows = baseline
    new_columns, new_rows = candidate
    common_columns = [col for col in old_columns if col in new_columns]
    return {
        "missing_columns": [col for col in old_columns if col not in new_columns],
        "missing_rows": [row_id for row_id in old_rows if row_id not in new_rows],
        "erased_cells": [
            {"id": row_id, "column": col}
            for row_id, row in old_rows.items()
            if row_id in new_rows
            for col in common_columns
            if row[col].strip() and not new_rows[row_id][col].strip()
        ],
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline")
    parser.add_argument("candidate")
    parser.add_argument("--key", required=True, help="exact header of unique row ID")
    args = parser.parse_args(argv)
    tables = []
    for label, path in (("baseline", args.baseline), ("candidate", args.candidate)):
        try:
            tables.append(read_table(path, args.key))
        except (OSError, ValueError) as error:
            print(json.dumps({"status": "invalid", "source": label, "error": str(error)}))
            return 2
    findings = compare(*tables)
    status = "regression" if any(findings.values()) else "ok"
    print(json.dumps({"status": status, **findings}, indent=2))
    return int(status == "regression")


if __name__ == "__main__":
    raise SystemExit(main())
