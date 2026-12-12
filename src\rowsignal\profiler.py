"""Streaming CSV and JSON Lines profiling with bounded value sketches."""

from __future__ import annotations

import csv
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, TextIO

from .models import DatasetProfile, FieldProfile, PROFILE_SCHEMA


@dataclass
class _FieldAccumulator:
    name: str
    unique_limit: int
    present_rows: int = 0
    null_rows: int = 0
    type_counts: dict[str, int] = field(default_factory=dict)
    unique: set[str] = field(default_factory=set)
    distinct_is_lower_bound: bool = False
    examples: list[str] = field(default_factory=list)
    numeric_min: float | None = None
    numeric_max: float | None = None

    def add(self, value: Any, *, csv_mode: bool) -> None:
        self.present_rows += 1
        kind, normalized = _kind(value, csv_mode=csv_mode)
        self.type_counts[kind] = self.type_counts.get(kind, 0) + 1
        if kind == "null":
            self.null_rows += 1
            return
        rendered = json.dumps(normalized, ensure_ascii=False, sort_keys=True, default=str)
        if rendered not in self.unique:
            if len(self.unique) < self.unique_limit:
                self.unique.add(rendered)
            else:
                self.distinct_is_lower_bound = True
        if len(self.examples) < 3 and rendered not in self.examples:
            self.examples.append(rendered)
        if kind in {"integer", "number"}:
            numeric = float(normalized)
            self.numeric_min = numeric if self.numeric_min is None else min(self.numeric_min, numeric)
            self.numeric_max = numeric if self.numeric_max is None else max(self.numeric_max, numeric)

    def freeze(self) -> FieldProfile:
        return FieldProfile(self.name, self.present_rows, self.null_rows,
                            dict(sorted(self.type_counts.items())), len(self.unique),
                            self.distinct_is_lower_bound, tuple(self.examples),
                            self.numeric_min, self.numeric_max)


def _kind(value: Any, *, csv_mode: bool) -> tuple[str, Any]:
    if csv_mode:
        text = "" if value is None else str(value).strip()
        if not text:
            return "null", None
        lowered = text.casefold()
        if lowered in {"true", "false"}:
            return "boolean", lowered == "true"
        try:
            integer = int(text)
        except ValueError:
            pass
        else:
            return "integer", integer
        try:
            number = float(text)
        except ValueError:
            return "string", text
        if number == number and abs(number) != float("inf"):
            return "number", number
        return "string", text
    if value is None:
        return "null", None
    if isinstance(value, bool):
        return "boolean", value
    if isinstance(value, int):
        return "integer", value
    if isinstance(value, float):
        return ("number", value) if value == value and abs(value) != float("inf") else ("string", str(value))
    if isinstance(value, str):
        return ("null", None) if not value.strip() else ("string", value)
    if isinstance(value, list):
        return "array", value
    if isinstance(value, dict):
        return "object", value
    return "string", str(value)


def _add_record(record: dict[str, Any], accumulators: dict[str, _FieldAccumulator],
                unique_limit: int, *, csv_mode: bool) -> None:
    for name, value in record.items():
        if name is None:
            continue
        field = accumulators.setdefault(name, _FieldAccumulator(name, unique_limit))
        field.add(value, csv_mode=csv_mode)


def _profile_csv(handle: TextIO, *, source_name: str, delimiter: str,
                 unique_limit: int) -> DatasetProfile:
    reader = csv.DictReader(handle, delimiter=delimiter)
    if reader.fieldnames is None:
        return DatasetProfile(PROFILE_SCHEMA, source_name, "csv", 0, (),
                              errors=("CSV file has no header row",))
    accumulators = {name: _FieldAccumulator(name, unique_limit)
                    for name in reader.fieldnames if name is not None}
    rows = 0
    invalid = 0
    errors: list[str] = []
    for line, record in enumerate(reader, start=2):
        rows += 1
        if None in record:
            invalid += 1
            if len(errors) < 20:
                errors.append(f"line {line}: extra values beyond the header columns")
        _add_record(record, accumulators, unique_limit, csv_mode=True)
    return DatasetProfile(PROFILE_SCHEMA, source_name, "csv", rows,
                          tuple(accumulators[name].freeze() for name in sorted(accumulators)),
                          invalid, tuple(errors))


def _profile_jsonl(handle: TextIO, *, source_name: str, unique_limit: int) -> DatasetProfile:
    accumulators: dict[str, _FieldAccumulator] = {}
    rows = 0
    invalid = 0
    errors: list[str] = []
    for line, raw in enumerate(handle, start=1):
        if not raw.strip():
            continue
        try:
            record = json.loads(raw)
        except json.JSONDecodeError as exc:
            invalid += 1
            if len(errors) < 20:
                errors.append(f"line {line}: invalid JSON ({exc.msg})")
            continue
        if not isinstance(record, dict):
            invalid += 1
            if len(errors) < 20:
                errors.append(f"line {line}: expected a JSON object, got {type(record).__name__}")
            continue
        rows += 1
        _add_record(record, accumulators, unique_limit, csv_mode=False)
    return DatasetProfile(PROFILE_SCHEMA, source_name, "jsonl", rows,
                          tuple(accumulators[name].freeze() for name in sorted(accumulators)),
                          invalid, tuple(errors))


def profile_file(path: str | Path, *, delimiter: str = ",",
                 unique_limit: int = 100) -> DatasetProfile:
    """Stream a CSV or JSONL file and return a bounded profile."""
    source = Path(path).expanduser().resolve()
    if not source.is_file():
        raise ValueError(f"data file does not exist: {source}")
    if unique_limit < 1:
        raise ValueError("unique_limit must be at least 1")
    if len(delimiter) != 1:
        raise ValueError("delimiter must be a single character")
    suffix = source.suffix.casefold()
    if suffix == ".csv":
        file_format = "csv"
    elif suffix in {".jsonl", ".ndjson"}:
        file_format = "jsonl"
    else:
        raise ValueError("supported input files are .csv, .jsonl, and .ndjson")
    try:
        with source.open("r", encoding="utf-8-sig", newline="") as handle:
            if file_format == "csv":
                return _profile_csv(handle, source_name=source.name,
                                    delimiter=delimiter, unique_limit=unique_limit)
            return _profile_jsonl(handle, source_name=source.name, unique_limit=unique_limit)
    except UnicodeDecodeError as exc:
        raise ValueError(f"input is not valid UTF-8: {source.name}") from exc
