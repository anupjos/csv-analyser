"""Core logic: read a CSV file and compute a summary."""

from __future__ import annotations

import csv
import statistics
from dataclasses import dataclass, field
from pathlib import Path


class InvalidFileTypeError(Exception):
    """Raised when the provided path does not have a .csv extension."""


class MalformedCSVError(Exception):
    """Raised when the CSV cannot be parsed or has inconsistent structure."""


@dataclass
class NumericStats:
    min: float
    mean: float
    max: float


@dataclass
class CSVSummary:
    row_count: int
    columns: list[str]
    numeric_stats: dict[str, NumericStats] = field(default_factory=dict)


def _try_float(value: str) -> float | None:
    value = value.strip()
    if value == "":
        return None
    try:
        return float(value)
    except ValueError:
        return None


def analyse_csv(path: str | Path) -> CSVSummary:
    """Read a CSV file and return a summary of its contents.

    Raises:
        FileNotFoundError: the path does not exist.
        InvalidFileTypeError: the path is not a .csv file.
        MalformedCSVError: the file cannot be parsed as CSV.
    """
    file_path = Path(path)

    if not file_path.exists():
        raise FileNotFoundError(f"No such file: {file_path}")

    if file_path.suffix.lower() != ".csv":
        raise InvalidFileTypeError(
            f"Expected a .csv file, got: {file_path.suffix or '(no extension)'}"
        )

    try:
        with file_path.open(newline="", encoding="utf-8") as f:
            reader = csv.reader(f)
            try:
                header = next(reader)
            except StopIteration:
                raise MalformedCSVError("CSV file is empty")

            rows: list[list[str]] = []
            for line_no, row in enumerate(reader, start=2):
                if len(row) != len(header):
                    raise MalformedCSVError(
                        f"Row {line_no} has {len(row)} columns, "
                        f"expected {len(header)}"
                    )
                rows.append(row)
    except UnicodeDecodeError as exc:
        raise MalformedCSVError(f"File is not valid UTF-8 text: {exc}") from exc
    except csv.Error as exc:
        raise MalformedCSVError(f"Could not parse CSV: {exc}") from exc

    numeric_stats: dict[str, NumericStats] = {}
    for col_index, col_name in enumerate(header):
        parsed: list[float] = []
        all_numeric = True
        for row in rows:
            maybe = _try_float(row[col_index])
            if maybe is None:
                if row[col_index].strip() != "":
                    all_numeric = False
                    break
            else:
                parsed.append(maybe)

        if all_numeric and parsed:
            numeric_stats[col_name] = NumericStats(
                min=min(parsed),
                mean=statistics.fmean(parsed),
                max=max(parsed),
            )

    return CSVSummary(
        row_count=len(rows),
        columns=header,
        numeric_stats=numeric_stats,
    )


def format_summary(summary: CSVSummary) -> str:
    """Render a CSVSummary as a human-readable string."""
    lines: list[str] = []
    lines.append(f"Rows: {summary.row_count}")
    lines.append(f"Columns ({len(summary.columns)}): {', '.join(summary.columns)}")

    if summary.numeric_stats:
        lines.append("")
        lines.append("Numeric columns:")
        name_width = max(len(name) for name in summary.numeric_stats)
        for name, stats in summary.numeric_stats.items():
            lines.append(
                f"  {name:<{name_width}}  "
                f"min={stats.min:g}  mean={stats.mean:g}  max={stats.max:g}"
            )
    else:
        lines.append("")
        lines.append("Numeric columns: (none detected)")

    return "\n".join(lines)
