"""Compare two profiles and classify likely schema and quality drift."""

from __future__ import annotations

from .models import DatasetProfile, DriftReport, FieldDrift


_SEVERITY = {"info": 0, "warning": 1, "breaking": 2}


def compare_profiles(baseline: DatasetProfile, candidate: DatasetProfile, *,
                     null_rate_threshold: float = 0.10) -> DriftReport:
    """Compare field sets, inferred types, null rates, and exact cardinalities."""
    if not 0 <= null_rate_threshold <= 1:
        raise ValueError("null_rate_threshold must be between 0 and 1")
    old_fields = {field.name: field for field in baseline.fields}
    new_fields = {field.name: field for field in candidate.fields}
    changes: list[FieldDrift] = []
    for name in sorted(set(old_fields) | set(new_fields)):
        old = old_fields.get(name)
        new = new_fields.get(name)
        tags: list[str] = []
        severity = "info"
        old_types = old.observed_types if old else ()
        new_types = new.observed_types if new else ()
        old_null = old.null_rate(baseline.row_count) if old else None
        new_null = new.null_rate(candidate.row_count) if new else None
        old_distinct = old.distinct_values if old else None
        new_distinct = new.distinct_values if new else None

        if old is None:
            tags.append("field-added")
            severity = "warning"
        elif new is None:
            tags.append("field-removed")
            severity = "breaking"
        else:
            if old_types != new_types:
                tags.append("types-changed")
                severity = "breaking"
            if new_null is not None and old_null is not None:
                if new_null - old_null >= null_rate_threshold and new_null > old_null:
                    tags.append("null-rate-up")
                    if _SEVERITY[severity] < _SEVERITY["warning"]:
                        severity = "warning"
                elif old_null - new_null >= null_rate_threshold and old_null > new_null:
                    tags.append("null-rate-down")
            if (old is not None and new is not None
                    and not old.distinct_is_lower_bound
                    and not new.distinct_is_lower_bound
                    and old_distinct != new_distinct):
                tags.append("distinct-count-changed")

        if tags:
            changes.append(FieldDrift(name, severity, tuple(tags), old_types, new_types,
                                      old_null, new_null, old_distinct, new_distinct))
    return DriftReport(baseline.source_name, candidate.source_name,
                       baseline.row_count, candidate.row_count,
                       null_rate_threshold, tuple(changes))
