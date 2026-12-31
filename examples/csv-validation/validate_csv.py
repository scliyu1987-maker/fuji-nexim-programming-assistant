"""Independent teaching example: validate generic, single-board CSV tables.

No machine formats, vendor SDKs, proprietary data structures or file writers.
Only Python's standard library is used.
"""
from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from pathlib import Path
import re
import sys
from typing import Callable, TextIO


PLACEMENT_COLUMNS = ("reference", "x_mm", "y_mm", "rotation_deg", "side")
BOM_COLUMNS = ("reference", "part_number")
NUMBER = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?")


@dataclass(frozen=True)
class Issue:
    """Line is the last physical line of the corresponding CSV record."""
    line: int
    code: str
    message: str


@dataclass
class Validation:
    rows: int
    issues: list[Issue]

    @property
    def valid(self) -> bool:
        return not self.issues


def exact_text(value: str) -> bool:
    """Avoid silently trimming, changing case, or coercing identifiers."""
    return bool(value) and value == value.strip() and not any(
        ord(char) < 32 or ord(char) == 127 for char in value
    )


def number(value: str) -> Decimal | None:
    """Reject NaN, infinity, whitespace, thousands separators and mixed text."""
    if len(value) > 128 or NUMBER.fullmatch(value) is None:
        return None
    try:
        result = Decimal(value)
    except InvalidOperation:
        return None
    return result if result.is_finite() else None


def placement_fields(row: dict[str, str], line: int) -> list[Issue]:
    issues = []
    for name in ("x_mm", "y_mm"):
        if number(row[name]) is None:
            issues.append(Issue(line, "invalid_coordinate", f"{name} must be a finite decimal in millimetres"))
    rotation = number(row["rotation_deg"])
    if rotation is None or not Decimal(0) <= rotation < Decimal(360):
        issues.append(Issue(line, "invalid_rotation", "rotation_deg must be in [0, 360)"))
    if row["side"] not in ("TOP", "BOTTOM"):
        issues.append(Issue(line, "invalid_side", "side must be TOP or BOTTOM"))
    return issues


def bom_fields(row: dict[str, str], line: int) -> list[Issue]:
    if not exact_text(row["part_number"]):
        return [Issue(line, "invalid_part_number", "part_number must be exact, nonempty text")]
    return []


def validate_table(
    stream: TextIO,
    required: tuple[str, ...],
    validate_fields: Callable[[dict[str, str], int], list[Issue]],
) -> Validation:
    """Validate rows without changing, writing or estimating any input value."""
    issues: list[Issue] = []
    references: dict[str, int] = {}
    count = 0
    reader = csv.reader(stream, strict=True)
    try:
        try:
            header = next(reader)
        except StopIteration:
            return Validation(0, [Issue(1, "missing_header", "CSV header is required")])
        if not header or any(not exact_text(v) for v in header):
            issues.append(Issue(reader.line_num, "invalid_header", "header names must be exact, nonempty text"))
        if len(header) != len(set(header)):
            # Dict-based parsing could otherwise discard a repeated column.
            issues.append(Issue(reader.line_num, "duplicate_header", "header contains duplicate names"))
        missing = [name for name in required if name not in header]
        if missing:
            issues.append(Issue(reader.line_num, "missing_columns", "missing columns: " + ", ".join(missing)))
        if issues:
            return Validation(0, issues)

        for values in reader:
            if values == []:  # Permit visually blank lines, not empty records.
                continue
            count += 1
            line = reader.line_num
            if len(values) != len(header):
                issues.append(Issue(line, "column_count", f"expected {len(header)} columns; received {len(values)}"))
                continue
            row = dict(zip(header, values))
            ref = row["reference"]
            if not exact_text(ref):
                issues.append(Issue(line, "invalid_reference", "reference must be exact, nonempty text"))
            elif ref in references:
                issues.append(Issue(line, "duplicate_reference", f"reference already appears on line {references[ref]}"))
            else:
                references[ref] = line
            issues.extend(validate_fields(row, line))
    except csv.Error:
        issues.append(Issue(max(1, reader.line_num), "malformed_csv", "invalid CSV syntax or oversized field"))
    if count == 0 and not issues:
        issues.append(Issue(reader.line_num or 1, "empty_table", "at least one data record is required"))
    return Validation(count, issues)


def validate_placements(stream: TextIO) -> Validation:
    return validate_table(stream, PLACEMENT_COLUMNS, placement_fields)


def validate_bom(stream: TextIO) -> Validation:
    return validate_table(stream, BOM_COLUMNS, bom_fields)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate two independent, generic CSV tables (read-only example).")
    parser.add_argument("placements", type=Path, help="UTF-8 placement CSV")
    parser.add_argument("bom", type=Path, help="UTF-8 BOM CSV (one reference per row)")
    args = parser.parse_args(argv)
    results = []
    for name, path, validator in (
        ("placements", args.placements, validate_placements),
        ("bom", args.bom, validate_bom),
    ):
        try:
            with path.open("r", encoding="utf-8-sig", newline="") as stream:
                result = validator(stream)
        except (OSError, UnicodeError):
            # Do not print absolute paths or raw table contents.
            print(f"{name}: could not read a UTF-8 CSV file", file=sys.stderr)
            return 2
        results.append(result)
        print(f"{name}: {result.rows} data record(s), {len(result.issues)} issue(s)")
        for issue in result.issues:
            print(f"  line {issue.line} [{issue.code}]: {issue.message}")
    if all(result.valid for result in results):
        print("PASS: demonstration CSV checks passed. No machine program was generated.")
        return 0
    print("FAIL: review the reported records. Input files were not modified.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
