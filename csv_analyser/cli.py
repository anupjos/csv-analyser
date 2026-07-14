"""Command-line entry point for csv-analyser."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence

from csv_analyser.analyser import (
    InvalidFileTypeError,
    MalformedCSVError,
    analyse_csv,
    format_summary,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="csv-analyser",
        description="Summarize a CSV file: row count, columns, and numeric stats.",
    )
    parser.add_argument("path", help="Path to the CSV file to analyse.")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    try:
        summary = analyse_csv(args.path)
    except FileNotFoundError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    except InvalidFileTypeError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    except MalformedCSVError as exc:
        print(f"Error: malformed CSV — {exc}", file=sys.stderr)
        return 2

    print(format_summary(summary))
    return 0


if __name__ == "__main__":
    sys.exit(main())
