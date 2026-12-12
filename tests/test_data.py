"""Tests for segmentation.data.  None of these touch the network."""

import pandas as pd
import pytest

from segmentation.data import (
    DEFAULT_PATH,
    EXPECTED_COLUMNS,
    load_wholesale,
    validate_wholesale,
)


def test_reads_an_existing_file(tmp_path):
    path = tmp_path / "sample.csv"
    path.write_text("Channel,Region,Fresh\n1,3,100\n2,3,200\n")
    df = load_wholesale(path)
    assert isinstance(df, pd.DataFrame)
    assert df.shape == (2, 3)
    assert df["Fresh"].sum() == 300


def test_missing_file_without_download_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_wholesale(tmp_path / "nope.csv", download=False)


def test_validate_reports_missing_columns():
    df = pd.DataFrame({"Channel": [1], "Region": [3]})
    problems = validate_wholesale(df)
    assert len(problems) == 1
    assert "Fresh" in problems[0]


def test_validate_reports_wrong_row_count_and_values():
    df = pd.DataFrame({col: [1, 2] for col in EXPECTED_COLUMNS})
    problems = validate_wholesale(df)
    text = " ".join(problems)
    assert "440 rows" in text
    assert "Fresh" in text
    assert "Channel" in text


@pytest.mark.skipif(not DEFAULT_PATH.exists(), reason="data file not downloaded yet")
def test_real_file_matches_published_figures():
    assert validate_wholesale(load_wholesale(download=False)) == []
