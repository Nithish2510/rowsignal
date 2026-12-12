"""Command line entry point for RowSignal."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .compare import compare_profiles
from .io import profile_or_load
from .profiler import profile_file
from .reports import drift_json, drift_markdown, profile_json, profile_markdown


def _write(content: str, output: str | None) -> None:
    if output:
        Path(output).write_text(content, encoding="utf-8")
    else:
        sys.stdout.write(content)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="rowsignal",
        description="Profile CSV and JSONL records locally and report schema drift.")
    commands = parser.add_subparsers(dest="command", required=True)
    profile = commands.add_parser("profile", help="profile one CSV or JSONL file")
    profile.add_argument("file")
    profile.add_argument("--delimiter", default=",")
    profile.add_argument("--unique-limit", type=int, default=100)
    profile.add_argument("--format", choices=("markdown", "json"), default="markdown")
    profile.add_argument("--output")
    compare = commands.add_parser("compare", help="compare two datasets or saved profiles")
    compare.add_argument("baseline")
    compare.add_argument("candidate")
    compare.add_argument("--delimiter", default=",")
    compare.add_argument("--unique-limit", type=int, default=100)
    compare.add_argument("--null-rate-threshold", type=float, default=0.10,
                         help="report a warning for increases at or above this fraction")
    compare.add_argument("--fail-on", choices=("never", "warning", "breaking"), default="breaking")
    compare.add_argument("--format", choices=("markdown", "json"), default="markdown")
    compare.add_argument("--output")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "profile":
            profile = profile_file(args.file, delimiter=args.delimiter,
                                   unique_limit=args.unique_limit)
            content = profile_markdown(profile) if args.format == "markdown" else profile_json(profile)
            _write(content, args.output)
            return 0
        if not 0 <= args.null_rate_threshold <= 1:
            raise ValueError("--null-rate-threshold must be between 0 and 1")
        baseline = profile_or_load(args.baseline, delimiter=args.delimiter,
                                   unique_limit=args.unique_limit)
        candidate = profile_or_load(args.candidate, delimiter=args.delimiter,
                                    unique_limit=args.unique_limit)
        report = compare_profiles(baseline, candidate,
                                  null_rate_threshold=args.null_rate_threshold)
        content = drift_markdown(report) if args.format == "markdown" else drift_json(report)
        _write(content, args.output)
        if args.fail_on == "warning" and (report.breaking_count or report.warning_count):
            return 1
        if args.fail_on == "breaking" and report.breaking_count:
            return 1
        return 0
    except (OSError, ValueError) as exc:
        parser.exit(2, f"rowsignal: error: {exc}\n")


if __name__ == "__main__":
    raise SystemExit(main())
