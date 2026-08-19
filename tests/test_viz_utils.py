import pandas as pd
import pytest

import viz_utils


@pytest.fixture
def sample_df():
    return pd.DataFrame({
        "numeric": [1, 2, 3, 4, 5],
        "category": ["A", "B", "A", "B", "C"],
        "with_missing": [1.0, None, 3.0, None, 5.0],
    })


class TestPlotMissingValues:
    def test_returns_figure(self, sample_df):
        fig = viz_utils.plot_missing_values(sample_df)
        assert fig is not None
        assert hasattr(fig, "layout")

    def test_no_missing(self):
        df = pd.DataFrame({"a": [1, 2, 3], "b": [4, 5, 6]})
        fig = viz_utils.plot_missing_values(df)
        assert fig is not None


class TestPlotColumnDistribution:
    def test_numeric(self, sample_df):
        fig = viz_utils.plot_column_distribution(sample_df, "numeric")
        assert fig is not None

    def test_categorical(self, sample_df):
        fig = viz_utils.plot_column_distribution(sample_df, "category")
        assert fig is not None


class TestPlotCorrelationMatrix:
    def test_returns_figure(self, sample_df):
        fig = viz_utils.plot_correlation_matrix(sample_df)
        assert fig is not None

    def test_single_numeric_column(self):
        df = pd.DataFrame({"a": [1, 2, 3]})
        fig = viz_utils.plot_correlation_matrix(df)
        assert fig is None


class TestPlotBoxplots:
    def test_returns_figure(self, sample_df):
        fig = viz_utils.plot_boxplots(sample_df)
        assert fig is not None

    def test_no_numeric(self):
        df = pd.DataFrame({"cat": ["a", "b", "c"]})
        fig = viz_utils.plot_boxplots(df)
        assert fig is not None


class TestPlotDataTypes:
    def test_returns_figure(self, sample_df):
        fig = viz_utils.plot_data_types(sample_df)
        assert fig is not None


class TestPlotMissingHeatmap:
    def test_with_missing(self, sample_df):
        fig = viz_utils.plot_missing_heatmap(sample_df)
        assert fig is not None

    def test_no_missing(self):
        df = pd.DataFrame({"a": [1, 2, 3]})
        fig = viz_utils.plot_missing_heatmap(df)
        assert fig is not None


class TestPlotQualityGauge:
    def test_high_score(self):
        fig = viz_utils.plot_quality_gauge(90.0)
        assert fig is not None

    def test_low_score(self):
        fig = viz_utils.plot_quality_gauge(30.0)
        assert fig is not None

    def test_medium_score(self):
        fig = viz_utils.plot_quality_gauge(65.0)
        assert fig is not None
