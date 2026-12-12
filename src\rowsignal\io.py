"""Load saved profiles or create them directly from supported data files."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .models import DatasetProfile, FieldProfile, PROFILE_SCHEMA
from .profiler import profile_file


def load_profile(path: str | Path) -> DatasetProfile:
    source = Path(path).expanduser().resolve()
    try:
        data: Any = json.loads(source.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"cannot read saved RowSignal profile: {source}") from exc
    if not isinstance(data, dict) or data.get("profile_schema") != PROFILE_SCHEMA:
        raise ValueError(f"file is not a {PROFILE_SCHEMA} profile: {source.name}")
    try:
        fields = tuple(FieldProfile(
            name=item["name"], present_rows=int(item["present_rows"]),
            null_rows=int(item["null_rows"]),
            type_counts={str(key): int(value) for key, value in item["type_counts"].items()},
            distinct_values=int(item["distinct_values"]),
            distinct_is_lower_bound=bool(item["distinct_is_lower_bound"]),
            examples=tuple(str(value) for value in item.get("examples", [])),
            numeric_min=item.get("numeric_min"), numeric_max=item.get("numeric_max"),
        ) for item in data["fields"])
        return DatasetProfile(PROFILE_SCHEMA, str(data["source_name"]), str(data["format"]),
                              int(data["row_count"]), fields, int(data.get("invalid_rows", 0)),
                              tuple(str(value) for value in data.get("errors", [])))
    except (AttributeError, KeyError, TypeError, ValueError) as exc:
        raise ValueError(f"profile has an invalid structure: {source.name}") from exc


def profile_or_load(path: str | Path, *, delimiter: str = ",",
                    unique_limit: int = 100) -> DatasetProfile:
    source = Path(path)
    if source.suffix.casefold() == ".json":
        return load_profile(source)
    return profile_file(source, delimiter=delimiter, unique_limit=unique_limit)
