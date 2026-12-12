# Known limits

- Type inference cannot know business semantics. Dates, currencies, postal codes, identifiers, and enumerations remain strings unless they match the simple boolean/integer/number rules.
- CSV has no native type metadata. Leading zeroes in numeric-looking identifiers may be lost from the inferred type; the source values are not modified.
- Null rates combine missing keys and explicit null/blank values. The report does not distinguish a missing field from an intentional null in its summary metric.
- JSONL records must be objects. Arrays and scalar JSON values are reported as invalid rows.
- Distinct counts stop growing at the configured cap. Capped counts are lower bounds and are excluded from exact-cardinality drift checks.
- Three representative examples per field are stored in a profile. A profile is not guaranteed to be safe to share even though it excludes full rows.
- Nested JSON objects and arrays are treated as object/array values; nested paths are not flattened.
- The null-rate threshold is absolute. RowSignal does not calculate confidence intervals or account for sample size.
- Type-set comparison is intentionally strict. A baseline integer column that gains a single string value is marked breaking even if most values remain integers.
- RowSignal reads local UTF-8 files only; it has no database connector, cloud storage support, compression support, or schema registry integration.
