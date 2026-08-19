import pandas as pd
import pytest
from src.analysis.territory import get_territory_profile, compare_territories, get_national_summary, search_data


def test_territory_profile():
    profile = get_territory_profile("Dakar", 2024)
    assert profile["region"] == "Dakar"
    assert len(profile["indicators"]) > 0


def test_compare_territories():
    comp = compare_territories("Dakar", "Thies", 2024)
    assert comp["region_a"] == "Dakar"
    assert comp["region_b"] == "Thies"
    assert len(comp["indicators"]) > 0


def test_national_summary():
    summary = get_national_summary(2024)
    assert "year" in summary
    assert "totals" in summary
    assert "averages" in summary


def test_search_data():
    results = search_data("population")
    assert len(results) > 0


def test_search_data_region():
    results = search_data("dakar")
    assert len(results) > 0
