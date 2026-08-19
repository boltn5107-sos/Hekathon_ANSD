import pandas as pd
from src.ingestion.data_loader import load_dataset, get_indicator_label


def get_territory_profile(region: str, year: int = None) -> dict:
    datasets = {
        "population": load_dataset("population"),
        "demographie": load_dataset("demographie"),
        "education": load_dataset("education"),
        "sante": load_dataset("sante"),
        "economie": load_dataset("economie"),
    }

    profile = {"region": region, "year": year, "indicators": {}}

    for dataset_name, df in datasets.items():
        filtered = df[df["Region"] == region]
        if year:
            filtered = filtered[filtered["Annee"] == year]

        if not filtered.empty:
            latest = filtered.iloc[-1] if not year else filtered.iloc[0]
            for col in filtered.select_dtypes(include="number").columns:
                if col == "Annee":
                    continue
                profile["indicators"][col] = {
                    "value": float(latest[col]),
                    "label": get_indicator_label(col),
                    "dataset": dataset_name,
                }

    return profile


def compare_territories(region_a: str, region_b: str, year: int = None) -> dict:
    datasets = {
        "population": load_dataset("population"),
        "demographie": load_dataset("demographie"),
        "education": load_dataset("education"),
        "sante": load_dataset("sante"),
        "economie": load_dataset("economie"),
    }

    comparison = {"region_a": region_a, "region_b": region_b, "year": year, "indicators": []}

    for dataset_name, df in datasets.items():
        a_data = df[df["Region"] == region_a]
        b_data = df[df["Region"] == region_b]

        if year:
            a_data = a_data[a_data["Annee"] == year]
            b_data = b_data[b_data["Annee"] == year]

        if a_data.empty or b_data.empty:
            continue

        a_row = a_data.iloc[0]
        b_row = b_data.iloc[0]

        for col in df.select_dtypes(include="number").columns:
            if col == "Annee":
                continue
            val_a = float(a_row[col])
            val_b = float(b_row[col])
            diff = val_a - val_b
            diff_pct = (diff / max(abs(val_b), 0.001)) * 100

            comparison["indicators"].append({
                "indicator": col,
                "label": get_indicator_label(col),
                "dataset": dataset_name,
                "value_a": val_a,
                "value_b": val_b,
                "difference": round(diff, 2),
                "difference_pct": round(diff_pct, 1),
                "winner": region_a if val_a > val_b else region_b if val_b > val_a else "Egalite",
            })

    return comparison


def get_national_summary(year: int = None) -> dict:
    datasets = {
        "population": load_dataset("population"),
        "demographie": load_dataset("demographie"),
        "education": load_dataset("education"),
        "sante": load_dataset("sante"),
        "economie": load_dataset("economie"),
    }

    summary = {"year": year, "totals": {}, "averages": {}, "min_max": {}}

    for dataset_name, df in datasets.items():
        if year:
            df = df[df["Annee"] == year]

        for col in df.select_dtypes(include="number").columns:
            if col == "Annee":
                continue
            label = get_indicator_label(col)
            if "Population" in col and "Taux" not in col:
                summary["totals"][label] = int(df[col].sum())
            summary["averages"][label] = round(df[col].mean(), 1)
            summary["min_max"][label] = {
                "min": round(df[col].min(), 1),
                "max": round(df[col].max(), 1),
                "min_region": df.loc[df[col].idxmin(), "Region"] if not df.empty else "",
                "max_region": df.loc[df[col].idxmax(), "Region"] if not df.empty else "",
            }

    return summary


def search_data(query: str) -> list[dict]:
    datasets = {
        "population": load_dataset("population"),
        "demographie": load_dataset("demographie"),
        "education": load_dataset("education"),
        "sante": load_dataset("sante"),
        "economie": load_dataset("economie"),
    }

    results = []
    query_lower = query.lower()

    for dataset_name, df in datasets.items():
        for col in df.columns:
            if query_lower in col.lower():
                results.append({
                    "dataset": dataset_name,
                    "column": col,
                    "label": get_indicator_label(col),
                    "sample_values": df[col].dropna().head(5).tolist(),
                })

        for region in df["Region"].unique():
            if query_lower in region.lower():
                results.append({
                    "dataset": dataset_name,
                    "region": region,
                    "label": f"Donnees {dataset_name} pour {region}",
                    "sample_values": df[df["Region"] == region].iloc[0].to_dict(),
                })

    return results
