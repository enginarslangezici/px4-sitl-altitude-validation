import pandas as pd
import pytest

from analysis.report import corr_slope, md_table, mean_std


def test_md_table_formats_ints_strings_and_floats():
    df = pd.DataFrame({"log": ["a", "b"], "n": [1, 2], "x": [0.5, 1.23456]})
    expected = "| log | n | x |\n|---|---|---|\n| a | 1 | 0.500 |\n| b | 2 | 1.235 |"
    assert md_table(df) == expected


def test_mean_std_uses_sample_standard_deviation():
    df = pd.DataFrame({"a": [1.0, 2.0, 3.0], "b": [2.0, 4.0, 6.0]})
    out = mean_std(df, ["a", "b"])
    assert list(out["metric"]) == ["a", "b"]
    assert out["mean"].tolist() == pytest.approx([2.0, 4.0])
    assert out["std"].tolist() == pytest.approx([1.0, 2.0])


def test_corr_slope_of_a_straight_line():
    r, s = corr_slope([0, 1, 2, 3], [1, 3, 5, 7])
    assert r == pytest.approx(1.0)
    assert s == pytest.approx(2.0)
