import pandas as pd
import pytest
from src.visualization.charts import (
    plot_evolution, plot_bar_comparison, plot_radar,
    plot_quality_gauge, plot_treemap, plot_multi_indicators,
)
from src.ingestion.data_loader import load_dataset


def test_plot_evolution():
    df = load_dataset("population")
    fig = plot_evolution(df, "Population_Totale")
    assert fig is not None


def test_plot_bar_comparison():
    df = load_dataset("population")
    fig = plot_bar_comparison(df, "Population_Totale", 2024)
    assert fig is not None


def test_plot_quality_gauge():
    fig = plot_quality_gauge(75.0)
    assert fig is not None


def test_plot_radar():
    df = load_dataset("demographie")
    fig = plot_radar(df, ["Taux_Natalite", "Taux_Mortalite"], "Dakar", 2024)
    assert fig is not None


def test_plot_treemap():
    df = load_dataset("population")
    fig = plot_treemap(df, "Population_Totale", 2024)
    assert fig is not None
