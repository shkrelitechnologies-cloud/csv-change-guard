# Contributing to CSV Change Guard

The goal is to catch accidental data loss before a CSV import, without uploading a catalog or modifying either input.

## Report a false alarm or a missed loss

Share the command, your Python version, expected result and actual result. Include the smallest **synthetic** pair of CSV files that reproduces it. For example, replace real SKUs, customer names, prices and warehouses with invented values. The JSON report includes row IDs and column names, so sanitize it as well.

## Make a change

1. Open an issue for a new rule or a change to the report format so the intended behavior is clear.
2. Add a test or extend an existing one. Cover both the change you want and a nearby case that should still pass.
3. Run `python -B -m unittest -v`. If changing installation or CLI arguments, install locally and run `csv-change-guard --help` too.
4. Keep runtime dependencies at zero unless the issue establishes a reason to add one. Keep the exit codes and the documented JSON fields compatible, or call out a planned breaking change.

Useful contributions include reproducible examples from different CSV exporters, compatibility testing, clearer diagnostics and fixes for missing or incorrect findings.
