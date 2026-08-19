import pandas as pd
import numpy as np


def clean_dataframe(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    report = {
        "duplicates_removed": 0,
        "missing_filled": 0,
        "type_conversions": 0,
        "outliers_handled": 0,
    }

    df = df.copy()
    original_rows = len(df)

    dup_count = df.duplicated().sum()
    df = df.drop_duplicates()
    report["duplicates_removed"] = int(dup_count)

    for col in df.columns:
        missing = df[col].isnull().sum()
        if missing > 0:
            if pd.api.types.is_numeric_dtype(df[col]):
                df[col] = df[col].fillna(df[col].median())
            elif pd.api.types.is_datetime64_any_dtype(df[col]):
                df[col] = df[col].fillna(method="ffill")
            else:
                mode_val = df[col].mode()
                df[col] = df[col].fillna(mode_val[0] if len(mode_val) > 0 else "Inconnu")
            report["missing_filled"] += int(missing)

    for col in df.select_dtypes(include="object").columns:
        if col in ["Region", "Source"]:
            continue
        try:
            converted = pd.to_numeric(df[col].astype(str).str.replace(",", ".").str.replace(r"[^\d.\-]", "", regex=True), errors="coerce")
            valid_ratio = converted.notna().sum() / max(converted.notna().sum() + converted.isna().sum(), 1)
            if valid_ratio > 0.8 and df[col].notna().sum() > 0:
                df[col] = converted
                report["type_conversions"] += 1
        except Exception:
            pass

    for col in df.select_dtypes(include=[np.number]).columns:
        q1 = df[col].quantile(0.25)
        q3 = df[col].quantile(0.75)
        iqr = q3 - q1
        outlier_mask = (df[col] < q1 - 3 * iqr) | (df[col] > q3 + 3 * iqr)
        outlier_count = outlier_mask.sum()
        if outlier_count > 0 and outlier_count < len(df) * 0.05:
            df.loc[outlier_mask, col] = df[col].median()
            report["outliers_handled"] += int(outlier_count)

    for col in df.select_dtypes(include="object").columns:
        df[col] = df[col].astype(str).str.strip()

    return df, report


def validate_dataframe(df: pd.DataFrame) -> dict:
    issues = []
    total_cells = df.shape[0] * df.shape[1]

    missing_total = df.isnull().sum().sum()
    missing_pct = (missing_total / total_cells * 100) if total_cells > 0 else 0
    if missing_pct > 0:
        issues.append({"type": "Valeurs manquantes", "count": int(missing_total), "pct": round(missing_pct, 1)})

    dup_count = df.duplicated().sum()
    if dup_count > 0:
        issues.append({"type": "Doublons", "count": int(dup_count), "pct": round(dup_count / max(len(df), 1) * 100, 1)})

    for col in df.select_dtypes(include=[np.number]).columns:
        q1 = df[col].quantile(0.25)
        q3 = df[col].quantile(0.75)
        iqr = q3 - q1
        outliers = ((df[col] < q1 - 1.5 * iqr) | (df[col] > q3 + 1.5 * iqr)).sum()
        if outliers > 0:
            issues.append({"type": "Valeurs aberrantes", "column": col, "count": int(outliers)})

    completeness = round((1 - missing_pct / 100) * 100, 1) if total_cells > 0 else 100
    uniqueness = round((1 - dup_count / max(len(df), 1)) * 100, 1)
    score = round(completeness * 0.5 + uniqueness * 0.3 + 20 * 0.2, 1)

    return {
        "score": min(100, max(0, score)),
        "completeness": completeness,
        "uniqueness": uniqueness,
        "total_cells": total_cells,
        "issues": issues,
        "is_valid": len(issues) == 0,
    }


def compute_data_quality_score(df: pd.DataFrame) -> dict:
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

    return {
        "score": round(max(0, min(100, score)), 1),
        "details": {
            "completeness": round(completeness, 1),
            "uniqueness": round(uniqueness, 1),
            "type_consistency": round(type_score, 1),
            "missing_cells": int(missing),
            "duplicate_rows": int(duplicate_rows),
            "total_cells": total_cells,
        },
    }
