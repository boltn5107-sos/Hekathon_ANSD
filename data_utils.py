import io

import pandas as pd


def load_file(uploaded_file, file_type: str) -> pd.DataFrame:
    """Charge un fichier dans un DataFrame selon son type."""
    if file_type == "csv":
        return pd.read_csv(uploaded_file)
    elif file_type == "tsv":
        return pd.read_csv(uploaded_file, sep="\t")
    elif file_type in ("xlsx", "xls"):
        return pd.read_excel(uploaded_file, engine="openpyxl" if file_type == "xlsx" else "xlrd")
    elif file_type == "json":
        return pd.read_json(uploaded_file)
    elif file_type == "parquet":
        return pd.read_parquet(uploaded_file)
    else:
        raise ValueError(f"Type de fichier non supporte : {file_type}")


def get_supported_extensions() -> dict[str, str]:
    """Retourne les extensions supportees et leurs descriptions."""
    return {
        "csv": "CSV (Comma Separated Values)",
        "tsv": "TSV (Tab Separated Values)",
        "xlsx": "Excel (.xlsx)",
        "xls": "Excel ancien format (.xls)",
        "json": "JSON (JavaScript Object Notation)",
        "parquet": "Parquet (format columnar)",
    }


def get_file_type(uploaded_file) -> str | None:
    """Detecte le type de fichier a partir de son extension."""
    if uploaded_file is None:
        return None
    name = uploaded_file.name.lower()
    if name.endswith(".csv"):
        return "csv"
    elif name.endswith(".tsv"):
        return "tsv"
    elif name.endswith(".xlsx"):
        return "xlsx"
    elif name.endswith(".xls"):
        return "xls"
    elif name.endswith(".json"):
        return "json"
    elif name.endswith(".parquet"):
        return "parquet"
    return None


def compute_quality_score(df: pd.DataFrame) -> dict:
    """Calcule un score de qualite du dataset de 0 a 100."""
    total_cells = df.shape[0] * df.shape[1]
    if total_cells == 0:
        return {"score": 0, "details": {}}

    missing = df.isnull().sum().sum()
    missing_pct = (missing / total_cells) * 100

    duplicate_rows = df.duplicated().sum()
    duplicate_pct = (duplicate_rows / df.shape[0]) * 100 if df.shape[0] > 0 else 0

    completeness = 100 - missing_pct
    uniqueness = 100 - duplicate_pct

    type_issues = 0
    for col in df.columns:
        if pd.api.types.is_string_dtype(df[col]):
            sample = df[col].dropna().head(100)
            if len(sample) > 0:
                numeric_count = sample.astype(str).str.match(r"^-?\d+\.?\d*$").sum()
                if numeric_count > len(sample) * 0.8:
                    type_issues += 1

    type_score = max(0, 100 - (type_issues / max(df.shape[1], 1)) * 100)

    score = (completeness * 0.4) + (uniqueness * 0.3) + (type_score * 0.3)
    score = round(score, 1)

    return {
        "score": max(0, min(100, score)),
        "details": {
            "completeness": round(completeness, 1),
            "uniqueness": round(uniqueness, 1),
            "type_consistency": round(type_score, 1),
            "missing_cells": int(missing),
            "duplicate_rows": int(duplicate_rows),
            "total_cells": total_cells,
        }
    }


def profile_dataframe(df: pd.DataFrame) -> dict:
    """Genere un rapport de profiling complet du DataFrame."""
    profile = {
        "shape": {"rows": df.shape[0], "columns": df.shape[1]},
        "columns": [],
        "missing_summary": {},
        "duplicates": int(df.duplicated().sum()),
    }

    for col in df.columns:
        col_info = {
            "name": col,
            "dtype": str(df[col].dtype),
            "missing": int(df[col].isnull().sum()),
            "missing_pct": round((df[col].isnull().sum() / len(df)) * 100, 2),
            "unique": int(df[col].nunique()),
            "unique_pct": round((df[col].nunique() / max(len(df), 1)) * 100, 2),
        }

        if pd.api.types.is_numeric_dtype(df[col]):
            desc = df[col].describe()
            col_info["stats"] = {
                "mean": round(float(desc.get("mean", 0)), 2),
                "std": round(float(desc.get("std", 0)), 2),
                "min": round(float(desc.get("min", 0)), 2),
                "max": round(float(desc.get("max", 0)), 2),
                "median": round(float(df[col].median()), 2),
            }
            q1 = df[col].quantile(0.25)
            q3 = df[col].quantile(0.75)
            iqr = q3 - q1
            outliers = int(((df[col] < q1 - 1.5 * iqr) | (df[col] > q3 + 1.5 * iqr)).sum())
            col_info["outliers"] = outliers

        elif pd.api.types.is_datetime64_any_dtype(df[col]):
            col_info["stats"] = {
                "min": str(df[col].min()),
                "max": str(df[col].max()),
            }
        else:
            top_values = df[col].value_counts().head(5).to_dict()
            col_info["top_values"] = {str(k): int(v) for k, v in top_values.items()}

        profile["columns"].append(col_info)

    for col in df.columns:
        missing = int(df[col].isnull().sum())
        if missing > 0:
            profile["missing_summary"][col] = missing

    return profile


def detect_type_issues(df: pd.DataFrame) -> list[dict]:
    """Detecte les problemes de types dans les colonnes."""
    issues = []
    for col in df.columns:
        if pd.api.types.is_string_dtype(df[col]):
            sample = df[col].dropna().head(200)
            if len(sample) == 0:
                continue

            numeric_count = sample.astype(str).str.match(r"^-?\d+[.,]?\d*$").sum()
            if numeric_count > len(sample) * 0.7:
                issues.append({
                    "column": col,
                    "current_type": "object",
                    "suggested_type": "numeric",
                    "confidence": round(numeric_count / len(sample) * 100, 1),
                })

            date_formats = [r"^\d{4}-\d{2}-\d{2}", r"^\d{2}/\d{2}/\d{4}", r"^\d{2}-\d{2}-\d{4}"]
            date_count = sum(sample.astype(str).str.contains(fmt).sum() for fmt in date_formats)
            if date_count > len(sample) * 0.7:
                issues.append({
                    "column": col,
                    "current_type": "object",
                    "suggested_type": "datetime",
                    "confidence": round(date_count / len(sample) * 100, 1),
                })

    return issues


def convert_column(df: pd.DataFrame, col: str, target_type: str) -> pd.DataFrame:
    """Convertit une colonne vers le type cible."""
    df = df.copy()
    if target_type == "numeric":
        df[col] = pd.to_numeric(df[col].astype(str).str.replace(",", ".").str.replace(r"[^\d.\-]", "", regex=True), errors="coerce")
    elif target_type == "datetime":
        df[col] = pd.to_datetime(df[col], errors="coerce", dayfirst=True)
    elif target_type == "category":
        df[col] = df[col].astype("category")
    return df


def get_column_suggestions(df: pd.DataFrame, col: str) -> list[str]:
    """Suggere des actions de nettoyage pour une colonne specifique."""
    suggestions = []
    series = df[col]

    missing = series.isnull().sum()
    if missing > 0:
        suggestions.append(f"Remplir les {missing} valeurs manquantes")

    if pd.api.types.is_string_dtype(series):
        unique_ratio = series.nunique() / max(len(series), 1)
        if unique_ratio < 0.1:
            suggestions.append("Convertir en categorie")

        stripped = series.str.strip()
        if not stripped.equals(series):
            suggestions.append("Supprimer les espaces en début/fin")

    if pd.api.types.is_numeric_dtype(series):
        q1 = series.quantile(0.25)
        q3 = series.quantile(0.75)
        iqr = q3 - q1
        outliers = ((series < q1 - 1.5 * iqr) | (series > q3 + 1.5 * iqr)).sum()
        if outliers > 0:
            suggestions.append(f"Gerer {outliers} valeurs aberrantes")

    return suggestions


def export_dataframe(df: pd.DataFrame, format_type: str) -> bytes:
    """Exporte le DataFrame dans le format specifie."""
    if format_type == "csv":
        return df.to_csv(index=False).encode("utf-8")
    elif format_type == "tsv":
        return df.to_csv(index=False, sep="\t").encode("utf-8")
    elif format_type == "json":
        return df.to_json(orient="records", force_ascii=False).encode("utf-8")
    elif format_type == "parquet":
        buffer = io.BytesIO()
        df.to_parquet(buffer, index=False)
        return buffer.getvalue()
    elif format_type == "xlsx":
        buffer = io.BytesIO()
        df.to_excel(buffer, index=False, engine="openpyxl")
        return buffer.getvalue()
    return b""
