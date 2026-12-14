# CSV Change Guard

Catch data loss before importing a new catalog export or replacing a spreadsheet. CSV Change Guard matches rows by a unique key and reports missing rows, missing columns and formerly nonblank cells that became blank. It reads both files without modifying them and needs only Python 3.9+.

```sh
python3 csv_change_guard.py examples/baseline.csv examples/candidate.csv --key sku
```

The example exits 1: the candidate removes the `warehouse` column and `VSE-303` row, and loses the price for `BWL-202`. Added rows/columns, reordering and changes from one nonblank value to another are allowed. For intentional deletions, review the findings and handle the nonzero exit in your import workflow.

| Exit | Meaning |
| --- | --- |
| 0 | No detected losses |
| 1 | At least one missing row, missing column or erased cell |
| 2 | Invalid input or command line |

Valid invocations emit JSON to stdout. Malformed command lines use argparse diagnostics on stderr. JSON reports row IDs and column names, not cell contents, so handle the report accordingly. Missing rows and columns are not emitted again as individual erased cells.

Inputs must be comma-separated UTF-8 (BOM permitted), with one header record, unique nonblank headers and the same number of fields in every record. Key headers and row IDs are matched exactly, including case and surrounding spaces. An empty or whitespace-only field is considered blank. Files are loaded into memory. The tool is not a schema validator or a complete CSV diff.

Run tests with `python3 -m unittest -v`.
