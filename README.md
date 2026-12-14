# CSV Change Guard

Catch data loss before importing a new catalog export or replacing a spreadsheet. CSV Change Guard matches rows by a unique key and reports missing rows, missing columns and formerly nonblank cells that became blank. It reads both files without modifying them. Python 3.9+; no runtime packages required.

## Run or install

Run directly from the source checkout, even offline:

```sh
python3 csv_change_guard.py examples/baseline.csv examples/candidate.csv --key sku
```

Or install from the checkout into your active virtual environment with `python -m pip install .`. The build can download setuptools, but the CLI has no runtime dependencies. To build offline, first ensure setuptools 77+ (and any dependencies of the installed version) is already installed in the build environment:

```sh
python -m pip wheel --no-index --no-deps --no-build-isolation --wheel-dir dist .
python -m pip install --no-index --no-deps dist/csv_change_guard-0.1.0-py3-none-any.whl
```

A prebuilt local wheel can be installed with the second command alone.

## Example: catch an accidental catalog overwrite

The baseline has three SKUs with warehouse and pricing data. The candidate drops the warehouse column, removes `VSE-303`, empties `BWL-202`'s price, and adds `PLT-404`. Run the installed command:

```sh
csv-change-guard examples/baseline.csv examples/candidate.csv --key sku
```

```json
{
  "status": "regression",
  "missing_columns": ["warehouse"],
  "missing_rows": ["VSE-303"],
  "erased_cells": [{"id": "BWL-202", "column": "price"}]
}
```

The command exits 1. Added rows/columns, reordering and changes from one nonblank value to another are allowed. Missing rows and columns are not emitted again as individual erased cells.

## Use in CI

Place a step like this before the import. Nonzero exits fail the step and the report is printed to the job log. Only print reports to a log whose audience is authorized to see the row IDs and column names.

```yaml
- name: Guard the catalog import
  run: |
    status=0
    python csv_change_guard.py baseline.csv candidate.csv --key sku > csv-guard.json || status=$?
    cat csv-guard.json
    exit "$status"
```

| Exit | Meaning |
| --- | --- |
| 0 | No detected losses |
| 1 | At least one missing row, missing column or erased cell |
| 2 | Invalid input or command line |

Valid invocations emit JSON to stdout, including file validation errors. Invalid command-line syntax uses argparse diagnostics on stderr.

## Limits

- Inputs must be comma-separated UTF-8 (BOM permitted), with one header record, unique nonblank headers and the same number of fields in every record. The parser uses Python's strict CSV mode, not a full RFC conformance checker.
- Key headers and IDs match exactly, including case and surrounding spaces. An empty or whitespace-only field is considered blank. Intentional row and column deletions still trigger findings.
- JSON includes row IDs and column names, not cell contents. Both inputs are loaded into memory. This tool is not a schema validator, import simulator or complete diff.

Run tests with `python -m unittest -v`. The included GitHub Actions workflow runs tests and installs/smoke-tests a wheel on Python 3.9 and 3.12.
