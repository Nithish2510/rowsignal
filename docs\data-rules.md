# Data rules

## Supported files

- `.csv`: UTF-8 or UTF-8 with a byte order mark. The default delimiter is a comma; choose another one with `--delimiter`.
- `.jsonl` and `.ndjson`: one JSON object per non-empty line. Blank lines are ignored.

JSON arrays as a single document, nested row arrays, spreadsheets, database tables, and compressed files are not supported.

## Type inference

CSV values are trimmed for type inference. Empty strings become nulls; case-insensitive `true` and `false` become booleans; integer syntax is checked before decimal/exponent syntax; remaining values are strings. No date, currency, identifier, or locale inference is attempted. A column of values like `0012` will be inferred as an integer, so quote or transform identifiers before profiling if leading zeroes are meaningful.

JSONL values preserve their JSON categories: null, boolean, integer, number, string, array, and object. Null is counted separately from the observed type set. A field that contains two non-null categories has a mixed type set.

## Missing and null

For JSONL, fields absent from an otherwise valid object count as missing. Explicit JSON `null` counts as null. For CSV, empty cells count as null; short rows produce empty values for the remaining header columns. RowSignal combines missing and explicit null values when it calculates a null rate.

## Cardinality and examples

Each field keeps an exact distinct-value set up to `--unique-limit`. If more values are seen, storage stops growing and the count is reported as a lower bound. Up to three example values are retained. Saved profiles can therefore include small data samples even though they never contain the full source dataset.

## Drift severity

- **Breaking:** removed fields or changed observed type sets.
- **Warning:** newly added fields or null/missing rate increases meeting the configured threshold.
- **Info:** null/missing rate decreases or an exact distinct-value count changes.

These are review priorities rather than universal compatibility rules. Downstream consumers may allow a removed column, or require a newly added field, depending on their own contracts.
