import pandas as pd
import numpy as np
import pytest
from src.cleaning.pipeline import clean_dataframe, validate_dataframe, compute_data_quality_score


def test_clean_dataframe_removes_duplicates():
    df = pd.DataFrame({"A": [1, 1, 2, 3], "B": ["a", "a", "b", "c"]})
    cleaned, report = clean_dataframe(df)
    assert report["duplicates_removed"] == 1
    assert len(cleaned) == 3


def test_clean_dataframe_fills_missing():
    df = pd.DataFrame({"A": [1.0, np.nan, 3.0], "B": ["x", None, "z"]})
    cleaned, report = clean_dataframe(df)
    assert report["missing_filled"] == 2
    assert cleaned.isnull().sum().sum() == 0


def test_validate_dataframe_clean():
    df = pd.DataFrame({"A": [1, 2, 3], "B": ["x", "y", "z"]})
    result = validate_dataframe(df)
    assert result["is_valid"] is True
    assert result["score"] >= 70


def test_validate_dataframe_with_issues():
    df = pd.DataFrame({"A": [1, 1, 1, np.nan], "B": ["x", "x", "y", None]})
    result = validate_dataframe(df)
    assert result["score"] < 100


def test_quality_score():
    df = pd.DataFrame({"A": [1, 2, 3, 4, 5], "B": ["a", "b", "c", "d", "e"]})
    result = compute_data_quality_score(df)
    assert 0 <= result["score"] <= 100
    assert "completeness" in result["details"]
    assert "uniqueness" in result["details"]


def test_quality_score_empty():
    df = pd.DataFrame()
    result = compute_data_quality_score(df)
    assert result["score"] == 0
