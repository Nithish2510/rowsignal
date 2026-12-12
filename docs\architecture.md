# Architecture

RowSignal has four layers: streaming input, profile records, comparison, and output.

## Profiling

`profiler.profile_file` selects a parser from the file extension and reads records one at a time. CSV uses `csv.DictReader`; JSON Lines parses one JSON value per line and accepts object records. Each field has an accumulator for present/null counts, observed type counts, a capped distinct set, three examples, and numeric bounds. The accumulator is converted to an immutable `FieldProfile` when reading finishes.

Memory use grows with the number of fields, the configured distinct limit, and a small fixed number of examples per field. It does not grow with the number of rows. Malformed JSONL records and CSV rows with extra cells are counted and surfaced in the profile.

## Saved profile format

Profiles use the `rowsignal-profile-v1` marker. They store aggregate information, the basename of the source file, and up to three example values per field. `io.load_profile` validates the marker and rebuilds dataclasses. Profile schema versions make later format changes explicit.

## Drift comparison

`compare.compare_profiles` aligns fields by exact name. Removed fields and changed inferred type sets are breaking; added fields and large null-rate increases are warnings; large decreases and exact cardinality changes are informational. Null rates treat absent keys as missing and combine them with explicit null/blank values.

## Reports and command line

`reports.py` serializes profiles and comparisons as JSON or Markdown. `cli.py` handles arguments, input selection, output writing, and `--fail-on` exit behavior. Library users can call `profile_file` and `compare_profiles` without invoking the CLI.
