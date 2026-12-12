"""JSON and Markdown views for data profiles and drift reports."""

from __future__ import annotations

import json
from dataclasses import asdict

from .models import DatasetProfile, DriftReport


def profile_json(profile: DatasetProfile) -> str:
    return json.dumps(asdict(profile), indent=2, ensure_ascii=False)


def drift_json(report: DriftReport) -> str:
    data = asdict(report)
    data["breaking_count"] = report.breaking_count
    data["warning_count"] = report.warning_count
    data["info_count"] = report.info_count
    data["risk_score"] = report.risk_score
    return json.dumps(data, indent=2, ensure_ascii=False)


def profile_markdown(profile: DatasetProfile) -> str:
    lines = [f"# RowSignal profile: `{profile.source_name}`", "",
             f"- Format: {profile.format}", f"- Rows: {profile.row_count}",
             f"- Fields: {len(profile.fields)}", f"- Invalid rows: {profile.invalid_rows}", "",
             "| Field | Types | Null / missing | Distinct values | Numeric range |",
             "| --- | --- | ---: | ---: | --- |"]
    for field in profile.fields:
        rate = field.null_rate(profile.row_count) * 100
        distinct = f">={field.distinct_values}" if field.distinct_is_lower_bound else str(field.distinct_values)
        numeric_range = (f"{field.numeric_min:g} – {field.numeric_max:g}"
                         if field.numeric_min is not None and field.numeric_max is not None else "—")
        lines.append(f"| `{field.name}` | {', '.join(field.observed_types) or 'null only'} | "
                     f"{rate:.1f}% | {distinct} | {numeric_range} |")
    if profile.errors:
        lines.extend(["", "## Input notes", ""])
        lines.extend(f"- {error}" for error in profile.errors)
    return "\n".join(lines) + "\n"


def drift_markdown(report: DriftReport) -> str:
    lines = ["# RowSignal drift comparison", "",
             f"- Baseline: `{report.baseline_name}` ({report.baseline_rows} rows)",
             f"- Candidate: `{report.candidate_name}` ({report.candidate_rows} rows)",
             f"- Null-rate increase threshold: {report.null_rate_threshold:.1%}",
             f"- Risk score: {report.risk_score}",
             f"- Breaking: {report.breaking_count}; warnings: {report.warning_count}; info: {report.info_count}", "",
             "| Field | Severity | Changes | Types before → after | Null rate before → after |",
             "| --- | --- | --- | --- | --- |"]
    if not report.changes:
        lines.append("| — | — | No drift detected | — | — |")
    for change in report.changes:
        old_rate = "—" if change.old_null_rate is None else f"{change.old_null_rate:.1%}"
        new_rate = "—" if change.new_null_rate is None else f"{change.new_null_rate:.1%}"
        old_types = ", ".join(change.old_types) or "—"
        new_types = ", ".join(change.new_types) or "—"
        lines.append(f"| `{change.name}` | **{change.severity}** | {', '.join(change.changes)} | "
                     f"{old_types} → {new_types} | {old_rate} → {new_rate} |")
    lines.append("")
    return "\n".join(lines)
