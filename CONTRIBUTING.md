# Contributing

Keep RowSignal stream-based, dependency-free, and clear about what each inferred statistic means.

## Development

```console
python -m pip install -e .
```

When changing parser behavior, add small CSV or JSONL examples and document how nulls, missing fields, and types are interpreted. Keep saved profiles versioned with `PROFILE_SCHEMA`. Avoid storing full rows or silently increasing the bounded-value limits.

Implementation changes should include focused tests for parser edge cases, comparison severity, and CLI exit behavior. Describe manual verification and the Python version in a pull request.

## Pull requests

Explain the user-visible change, the behavior for malformed input, and any privacy or memory implications. Prefer small changes that keep data-reading, comparison, and report formatting separate.
