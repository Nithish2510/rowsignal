"""Immutable profile and comparison records used by RowSignal."""

from __future__ import annotations

from dataclasses import dataclass, field


PROFILE_SCHEMA = "rowsignal-profile-v1"


@dataclass(frozen=True)
class FieldProfile:
    name: str
    present_rows: int
    null_rows: int
    type_counts: dict[str, int]
    distinct_values: int
    distinct_is_lower_bound: bool
    examples: tuple[str, ...] = ()
    numeric_min: float | None = None
    numeric_max: float | None = None

    @property
    def observed_types(self) -> tuple[str, ...]:
        return tuple(sorted(kind for kind, count in self.type_counts.items()
                            if kind != "null" and count > 0))

    def missing_rows(self, row_count: int) -> int:
        return max(0, row_count - self.present_rows)

    def null_rate(self, row_count: int) -> float:
        if row_count <= 0:
            return 0.0
        return (self.null_rows + self.missing_rows(row_count)) / row_count


@dataclass(frozen=True)
class DatasetProfile:
    profile_schema: str
    source_name: str
    format: str
    row_count: int
    fields: tuple[FieldProfile, ...]
    invalid_rows: int = 0
    errors: tuple[str, ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class FieldDrift:
    name: str
    severity: str
    changes: tuple[str, ...]
    old_types: tuple[str, ...]
    new_types: tuple[str, ...]
    old_null_rate: float | None
    new_null_rate: float | None
    old_distinct: int | None
    new_distinct: int | None


@dataclass(frozen=True)
class DriftReport:
    baseline_name: str
    candidate_name: str
    baseline_rows: int
    candidate_rows: int
    null_rate_threshold: float
    changes: tuple[FieldDrift, ...]

    @property
    def breaking_count(self) -> int:
        return sum(change.severity == "breaking" for change in self.changes)

    @property
    def warning_count(self) -> int:
        return sum(change.severity == "warning" for change in self.changes)

    @property
    def info_count(self) -> int:
        return sum(change.severity == "info" for change in self.changes)

    @property
    def risk_score(self) -> int:
        return self.breaking_count * 5 + self.warning_count * 2 + self.info_count
