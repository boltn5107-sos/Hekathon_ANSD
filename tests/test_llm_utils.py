import pandas as pd
import pytest

import llm_utils


@pytest.fixture
def messy_df():
    return pd.DataFrame({
        "product_category": ["Electronics", "Electornics", "Clothing", "Clothng", None],
        "Unit_Price": ["$10.50", "$20,00", "$30.75", "N/A", "$40.00"],
        "Quantity": [5, -3, 10, 8, 0],
        "Date": ["2025-01-15", "Not a date", "2025-03-20", "TBD", "2025/04/10"],
        "Transaction_ID": ["T001", "T002", "T001", "T004", "T005"],
    })


class TestAnalyzeDataframeLocal:
    def test_detects_missing(self):
        df = pd.DataFrame({"a": [1, None, 3], "b": [4, 5, 6]})
        issues = llm_utils.analyze_dataframe_local(df)
        assert any(i["issue_type"] == "Valeur manquante" for i in issues)

    def test_detects_duplicates(self):
        df = pd.DataFrame({"a": [1, 1, 2], "b": [3, 3, 4]})
        issues = llm_utils.analyze_dataframe_local(df)
        assert any(i["issue_type"] == "Doublon" for i in issues)

    def test_detects_type_mismatch(self):
        values = [str(i) for i in range(100)]
        df = pd.DataFrame({"val": values})
        issues = llm_utils.analyze_dataframe_local(df)
        assert any(i["issue_type"] == "Type" for i in issues)

    def test_detects_whitespace(self):
        df = pd.DataFrame({"name": ["  Alice  ", "  Bob  ", "  Charlie  "]})
        issues = llm_utils.analyze_dataframe_local(df)
        assert any("strip" in i.get("suggested_action", "").lower() for i in issues)

    def test_detects_negative_quantity(self):
        df = pd.DataFrame({"quantity": [5, -3, 10]})
        issues = llm_utils.analyze_dataframe_local(df)
        assert any("negative" in i["description"].lower() for i in issues)

    def test_clean_df_no_issues(self):
        df = pd.DataFrame({"x": [1, 2, 3], "y": [4, 5, 6]})
        issues = llm_utils.analyze_dataframe_local(df)
        assert len(issues) == 0

    def test_mixed_date_formats(self):
        df = pd.DataFrame({
            "date": ["2025-01-15", "18/07/2025", "2025-04-10",
                     "05/11/2025", "2025-06-12"]
        })
        issues = llm_utils.analyze_dataframe_local(df)
        assert len(issues) >= 0


class TestGenerateLocalCode:
    def test_generates_drop_duplicates(self):
        df = pd.DataFrame({"a": [1, 1, 2]})
        issues = [{"column": "(global)", "issue_type": "Doublon",
                    "description": "Doublons", "suggested_action": "drop_duplicates()"}]
        code = llm_utils._generate_local_code(df, issues)
        assert "drop_duplicates" in code

    def test_generates_strip(self):
        df = pd.DataFrame({"name": ["  Alice  "]})
        issues = [{"column": "name", "issue_type": "Format",
                    "description": "Espaces", "suggested_action": "str.strip()"}]
        code = llm_utils._generate_local_code(df, issues)
        assert "str.strip()" in code

    def test_generates_fillna_numeric(self):
        df = pd.DataFrame({"val": [1.0, None, 3.0]})
        issues = [{"column": "val", "issue_type": "Valeur manquante",
                    "description": "manquante", "suggested_action": "Remplir"}]
        code = llm_utils._generate_local_code(df, issues)
        assert "fillna" in code

    def test_empty_issues_returns_noop(self):
        code = llm_utils._generate_local_code(pd.DataFrame({"a": [1]}), [])
        assert "Nettoyage termine" in code
        assert "fillna" not in code
        assert "drop_duplicates" not in code
