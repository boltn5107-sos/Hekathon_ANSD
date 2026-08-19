import pandas as pd
import pytest
from src.ingestion.data_loader import load_dataset, get_available_datasets, get_regions, get_years, filter_data
from pathlib import Path

DATA_DIR = Path(__file__).parent.parent / "data" / "raw"


def test_load_dataset():
    df = load_dataset("population")
    assert isinstance(df, pd.DataFrame)
    assert len(df) > 0
    assert "Region" in df.columns
    assert "Annee" in df.columns


def test_all_datasets_exist():
    info = get_available_datasets()
    for name in info:
        df = load_dataset(name)
        assert len(df) > 0, f"Dataset {name} est vide"


def test_get_regions():
    regions = get_regions()
    assert len(regions) == 14
    assert "Dakar" in regions
    assert "Thies" in regions


def test_get_years():
    years = get_years()
    assert len(years) > 0
    assert 2015 in years
    assert 2024 in years


def test_filter_data_by_region():
    df = filter_data("population", regions=["Dakar"])
    assert len(df) > 0
    assert (df["Region"] == "Dakar").all()


def test_filter_data_by_year():
    df = filter_data("population", years=[2020])
    assert len(df) > 0
    assert (df["Annee"] == 2020).all()


def test_filter_data_combined():
    df = filter_data("population", regions=["Dakar"], years=[2020])
    assert len(df) == 1
