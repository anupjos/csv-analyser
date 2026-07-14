"""Tests for csv_analyser.analyser."""

from __future__ import annotations

from pathlib import Path

import pytest

from csv_analyser.analyser import (
    InvalidFileTypeError,
    MalformedCSVError,
    analyse_csv,
    format_summary,
)


FIXTURE = Path(__file__).parent / "sample.csv"


def test_analyse_sample_fixture() -> None:
    summary = analyse_csv(FIXTURE)

    assert summary.row_count == 4
    assert summary.columns == ["name", "age", "score", "city"]
    assert set(summary.numeric_stats) == {"age", "score"}

    age = summary.numeric_stats["age"]
    assert age.min == 25
    assert age.max == 40
    assert age.mean == pytest.approx(32.5)

    score = summary.numeric_stats["score"]
    assert score.min == 60.0
    assert score.max == 95.5
    assert score.mean == pytest.approx(79.0)


def test_format_summary_contains_expected_fields() -> None:
    summary = analyse_csv(FIXTURE)
    rendered = format_summary(summary)

    assert "Rows: 4" in rendered
    assert "name, age, score, city" in rendered
    assert "age" in rendered and "score" in rendered
    assert "city" not in rendered.split("Numeric columns:", 1)[1]


def test_missing_file_raises_file_not_found(tmp_path: Path) -> None:
    missing = tmp_path / "does_not_exist.csv"
    with pytest.raises(FileNotFoundError):
        analyse_csv(missing)


def test_wrong_extension_raises_invalid_file_type(tmp_path: Path) -> None:
    bad = tmp_path / "data.txt"
    bad.write_text("a,b\n1,2\n")
    with pytest.raises(InvalidFileTypeError):
        analyse_csv(bad)


def test_empty_file_raises_malformed(tmp_path: Path) -> None:
    empty = tmp_path / "empty.csv"
    empty.write_text("")
    with pytest.raises(MalformedCSVError):
        analyse_csv(empty)


def test_uneven_rows_raise_malformed(tmp_path: Path) -> None:
    uneven = tmp_path / "uneven.csv"
    uneven.write_text("a,b,c\n1,2,3\n4,5\n")
    with pytest.raises(MalformedCSVError):
        analyse_csv(uneven)


def test_all_text_columns_produce_no_numeric_stats(tmp_path: Path) -> None:
    text_only = tmp_path / "text.csv"
    text_only.write_text("first,last\nAda,Lovelace\nAlan,Turing\n")
    summary = analyse_csv(text_only)

    assert summary.row_count == 2
    assert summary.columns == ["first", "last"]
    assert summary.numeric_stats == {}


def test_mixed_column_is_not_numeric(tmp_path: Path) -> None:
    mixed = tmp_path / "mixed.csv"
    mixed.write_text("id,value\n1,10\n2,oops\n3,30\n")
    summary = analyse_csv(mixed)

    assert "id" in summary.numeric_stats
    assert "value" not in summary.numeric_stats


def test_blank_cells_are_ignored_for_numeric_detection(tmp_path: Path) -> None:
    with_blanks = tmp_path / "blanks.csv"
    with_blanks.write_text("x,y\n1,10\n,20\n3,\n")
    summary = analyse_csv(with_blanks)

    assert summary.numeric_stats["x"].min == 1
    assert summary.numeric_stats["x"].max == 3
    assert summary.numeric_stats["y"].min == 10
    assert summary.numeric_stats["y"].max == 20
