import io

import pandas as pd
import pytest

import data_utils


@pytest.fixture
def sample_df():
    return pd.DataFrame({
        "name": ["Alice", "Bob", "Charlie", None, "Eve"],
        "age": [25, 30, -5, 40, 999],
        "price": ["$10.50", "€20,00", "$30.75", "N/A", "$40.00"],
        "date": ["2025-01-15", "Not a date", "2025-03-20", "2025/04/10", "TBD"],
        "category": ["A", "B", "A", "B", "A"],
    })


@pytest.fixture
def clean_df():
    return pd.DataFrame({
        "x": [1, 2, 3, 4, 5],
        "y": [10, 20, 30, 40, 50],
        "label": ["a", "b", "c", "d", "e"],
    })


class TestLoadFile:
    def test_load_csv(self):
        csv_content = "col1,col2\n1,2\n3,4"
        df = data_utils.load_file(io.StringIO(csv_content), "csv")
        assert df.shape == (2, 2)
        assert list(df.columns) == ["col1", "col2"]

    def test_load_tsv(self):
        tsv_content = "col1\tcol2\n1\t2\n3\t4"
        df = data_utils.load_file(io.StringIO(tsv_content), "tsv")
        assert df.shape == (2, 2)

    def test_load_json(self):
        json_content = '[{"a": 1, "b": 2}, {"a": 3, "b": 4}]'
        df = data_utils.load_file(io.StringIO(json_content), "json")
        assert df.shape == (2, 2)

    def test_invalid_type_raises(self):
        with pytest.raises(ValueError, match="Type de fichier non supporte"):
            data_utils.load_file(io.StringIO(""), "xml")


class TestGetSupportedExtensions:
    def test_returns_dict(self):
        exts = data_utils.get_supported_extensions()
        assert isinstance(exts, dict)
        assert "csv" in exts
        assert "json" in exts
        assert "parquet" in exts

    def test_has_all_formats(self):
        exts = data_utils.get_supported_extensions()
        assert len(exts) >= 5


class TestGetFileType:
    def test_csv(self):
        class FakeFile:
            name = "data.csv"
        assert data_utils.get_file_type(FakeFile()) == "csv"

    def test_xlsx(self):
        class FakeFile:
            name = "data.xlsx"
        assert data_utils.get_file_type(FakeFile()) == "xlsx"

    def test_unknown(self):
        class FakeFile:
            name = "data.xml"
        assert data_utils.get_file_type(FakeFile()) is None

    def test_none(self):
        assert data_utils.get_file_type(None) is None


class TestComputeQualityScore:
    def test_perfect_score(self, clean_df):
        result = data_utils.compute_quality_score(clean_df)
        assert result["score"] == 100.0
        assert result["details"]["missing_cells"] == 0
        assert result["details"]["duplicate_rows"] == 0

    def test_with_missing(self):
        df = pd.DataFrame({"a": [1, None, 3], "b": [4, 5, None]})
        result = data_utils.compute_quality_score(df)
        assert result["score"] < 100
        assert result["details"]["missing_cells"] == 2

    def test_with_duplicates(self):
        df = pd.DataFrame({"a": [1, 1, 1], "b": [2, 2, 2]})
        result = data_utils.compute_quality_score(df)
        assert result["details"]["duplicate_rows"] == 2

    def test_empty_df(self):
        df = pd.DataFrame()
        result = data_utils.compute_quality_score(df)
        assert result["score"] == 0


class TestProfileDataframe:
    def test_basic_profile(self, clean_df):
        profile = data_utils.profile_dataframe(clean_df)
        assert profile["shape"]["rows"] == 5
        assert profile["shape"]["columns"] == 3
        assert len(profile["columns"]) == 3
        assert profile["duplicates"] == 0

    def test_numeric_stats(self):
        df = pd.DataFrame({"val": [10, 20, 30, 40, 50]})
        profile = data_utils.profile_dataframe(df)
        col_info = profile["columns"][0]
        assert "stats" in col_info
        assert col_info["stats"]["mean"] == 30.0
        assert "outliers" in col_info

    def test_categorical_top_values(self):
        df = pd.DataFrame({"cat": ["a", "a", "b", "b", "c"]})
        profile = data_utils.profile_dataframe(df)
        col_info = profile["columns"][0]
        assert "top_values" in col_info


class TestDetectTypeIssues:
    def test_numeric_in_object(self):
        values = [str(i) for i in range(100)]
        df = pd.DataFrame({"price": values})
        issues = data_utils.detect_type_issues(df)
        assert any(i["suggested_type"] == "numeric" for i in issues)

    def test_clean_types(self, clean_df):
        issues = data_utils.detect_type_issues(clean_df)
        assert len(issues) == 0


class TestConvertColumn:
    def test_to_numeric(self):
        df = pd.DataFrame({"val": ["10", "20", "30"]})
        result = data_utils.convert_column(df, "val", "numeric")
        assert pd.api.types.is_numeric_dtype(result["val"])

    def test_to_datetime(self):
        df = pd.DataFrame({"date": ["2025-01-15", "2025-03-20"]})
        result = data_utils.convert_column(df, "date", "datetime")
        assert pd.api.types.is_datetime64_any_dtype(result["date"])


class TestExportDataframe:
    def test_csv(self, clean_df):
        result = data_utils.export_dataframe(clean_df, "csv")
        assert isinstance(result, bytes)
        df_back = pd.read_csv(io.BytesIO(result))
        assert df_back.shape == clean_df.shape

    def test_json(self, clean_df):
        result = data_utils.export_dataframe(clean_df, "json")
        assert isinstance(result, bytes)

    def test_xlsx(self, clean_df):
        result = data_utils.export_dataframe(clean_df, "xlsx")
        assert isinstance(result, bytes)
        assert len(result) > 0

    def test_parquet(self, clean_df):
        result = data_utils.export_dataframe(clean_df, "parquet")
        assert isinstance(result, bytes)
        df_back = pd.read_parquet(io.BytesIO(result))
        assert df_back.shape == clean_df.shape
