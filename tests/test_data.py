"""Tests for segmentation.data.  None of these touch the network."""

import pandas as pd
import pytest

from segmentation.data import load_wholesale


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
