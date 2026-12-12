# Command reference

## `rowsignal profile FILE`

Profiles one CSV, JSONL, or NDJSON file and prints a Markdown table by default.

- `--delimiter CHAR`: CSV delimiter (default `,`).
- `--unique-limit N`: cap distinct values held per field (default `100`, minimum `1`).
- `--format markdown|json`: choose a human or saved-profile representation.
- `--output FILE`: write UTF-8 output to a file.

## `rowsignal compare BASELINE CANDIDATE`

Compares two raw data files, two saved profile JSON files, or one of each. Raw inputs are profiled as needed.

- `--delimiter CHAR`: delimiter used for raw CSV files.
- `--unique-limit N`: distinct cap used when profiling raw input files.
- `--null-rate-threshold FRACTION`: null/missing rate increase required for a warning, from `0` to `1` (default `0.10`).
- `--fail-on never|warning|breaking`: choose the nonzero exit condition (default `breaking`).
- `--format markdown|json`: choose the report format.
- `--output FILE`: write the report to a UTF-8 file.

Invalid inputs and profile structures exit with status 2. A completed comparison that crosses `--fail-on` exits with status 1. Otherwise it exits with status 0.
