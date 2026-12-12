# RowSignal

**Catch data shape changes before they reach a report or pipeline.** RowSignal profiles CSV and JSON Lines files on your computer, records field types, null and missing rates, distinct counts, and numeric ranges, then compares snapshots to highlight drift.

It streams rows, keeps only bounded examples and distinct-value sketches, and has no runtime dependencies. Data is not uploaded or copied into a saved profile; profiles contain aggregate counts, a few example values, and the input file's name.

## What it can do

- Profile CSV, JSONL, and NDJSON files without loading the whole dataset into memory.
- Infer field types, including mixed types, and report numeric ranges.
- Count nulls and missing fields separately through a combined null/missing rate.
- Keep at most a configured number of distinct values per field.
- Save versioned JSON profiles for later comparison.
- Compare raw files or saved profiles and flag added or removed fields, type changes, null-rate shifts, and exact cardinality changes.
- Emit Markdown or JSON reports and return a nonzero status when a chosen drift threshold is crossed.

## Install

Python 3.11 or newer is required.

```console
python -m pip install .
```

For development:

```console
python -m pip install -e .
```

## Quick start

Profile a sample CSV:

```console
rowsignal profile examples/baseline/customers.csv
```

Save a reusable profile, then compare another snapshot:

```console
rowsignal profile examples/baseline/customers.csv --format json --output baseline.profile.json
rowsignal compare baseline.profile.json examples/candidate/customers.csv
```

Fail a pipeline when warnings or breaking changes appear:

```console
rowsignal compare examples/baseline/customers.csv examples/candidate/customers.csv --fail-on warning
```

Set the minimum null-rate increase worth reporting (default 10 percentage points):

```console
rowsignal compare old.csv new.csv --null-rate-threshold 0.05
```

Profile a pipe-separated file and cap distinct-value storage at 250 values per field:

```console
rowsignal profile events.csv --delimiter "|" --unique-limit 250
```

Run without installing by using the editable install, then:

```console
python -m rowsignal --help
```

## Understanding the report

- **Types** lists non-null observed type families. CSV values are inferred from their text; JSONL keeps JSON's boolean, integer, number, array, object, and string types.
- **Null / missing** combines explicit null or blank values with fields absent from a row.
- **Distinct values** is exact up to `--unique-limit`; after the cap, the report marks the count as a lower bound.
- **Breaking** means a field disappeared or its inferred type set changed.
- **Warning** means a field appeared or its null/missing rate increased past the chosen threshold.
- **Info** means a large null-rate decrease or a known exact distinct count changed.

The `--fail-on` option makes the command suitable for a simple quality gate. The default exits nonzero for breaking changes; use `warning` to also fail on warnings or `never` to always return success when profiling completes.

## Example files

`examples/baseline/customers.csv` and `examples/candidate/customers.csv` show removed and added fields, a mixed type, and a null-rate increase. `examples/events.jsonl` demonstrates nested JSON values.

## Scope and privacy

RowSignal supports delimited CSV and JSON Lines object records. It does not connect to databases or object stores and does not infer business meaning. Type inference is heuristic, and schema drift is not automatically a defect. See [known limits](docs/limits.md) before using a report as a release gate.

Profile files include example values to make findings easier to interpret. Keep them in the same privacy boundary as the source data, or omit/clear examples before sharing them.

The name and this implementation were newly assembled for this repository; similar tools may exist elsewhere. No global uniqueness claim is possible.

## Project layout

```text
src/rowsignal/        streaming profiler, comparison model, reports, and CLI
docs/                 architecture, data rules, commands, and limitations
examples/             CSV and JSONL inputs that illustrate drift
```

## License

MIT. See [LICENSE](LICENSE).
