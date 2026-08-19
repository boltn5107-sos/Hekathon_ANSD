import json
import pandas as pd
from src.ingestion.data_loader import load_dataset, get_indicator_label, DATASETS_INFO
from src.analysis.territory import get_territory_profile, compare_territories


def answer_question(question: str) -> dict:
    question_lower = question.lower()

    datasets = {
        "population": load_dataset("population"),
        "demographie": load_dataset("demographie"),
        "education": load_dataset("education"),
        "sante": load_dataset("sante"),
        "economie": load_dataset("economie"),
    }

    regions = []
    for region_name in datasets["population"]["Region"].unique():
        if region_name.lower() in question_lower:
            regions.append(region_name)

    year = None
    for y in range(2015, 2026):
        if str(y) in question_lower:
            year = y
            break

    if any(w in question_lower for w in ["plus grand", "plus grande", "plus forte", "plus fort", "maximum", "max", "plus eleve", "plus elevee", "plus important", "plus importante"]):
        for dataset_name, df in datasets.items():
            if year:
                df = df[df["Annee"] == year]
            for col in df.select_dtypes(include="number").columns:
                if col == "Annee":
                    continue
                label = get_indicator_label(col).lower()
                keywords = label.split()
                indicator_words = col.lower().replace("_", " ").split()
                if any(k in question_lower for k in keywords) or any(k in question_lower for k in indicator_words):
                    max_idx = df[col].idxmax()
                    if pd.notna(max_idx):
                        row = df.loc[max_idx]
                        return {
                            "answer": f"La region avec le {get_indicator_label(col).lower()} le plus eleve est **{row['Region']}** avec **{row[col]:,.1f}** en {row['Annee']}.",
                            "data": {"region": row["Region"], "value": float(row[col]), "year": int(row["Annee"])},
                            "source": DATASETS_INFO[dataset_name]["source"],
                            "indicator": col,
                            "dataset": dataset_name,
                        }

    if any(w in question_lower for w in ["plus petit", "plus petite", "minimum", "min", "plus bas", "plus basse"]):
        for dataset_name, df in datasets.items():
            if year:
                df = df[df["Annee"] == year]
            for col in df.select_dtypes(include="number").columns:
                if col == "Annee":
                    continue
                label = get_indicator_label(col).lower()
                keywords = label.split()
                indicator_words = col.lower().replace("_", " ").split()
                if any(k in question_lower for k in keywords) or any(k in question_lower for k in indicator_words):
                    min_idx = df[col].idxmin()
                    if pd.notna(min_idx):
                        row = df.loc[min_idx]
                        return {
                            "answer": f"La region avec le {get_indicator_label(col).lower()} le plus bas est **{row['Region']}** avec **{row[col]:,.1f}** en {row['Annee']}.",
                            "data": {"region": row["Region"], "value": float(row[col]), "year": int(row["Annee"])},
                            "source": DATASETS_INFO[dataset_name]["source"],
                            "indicator": col,
                            "dataset": dataset_name,
                        }

    if any(w in question_lower for w in ["moyenne", "moyen", "average", "global", "national", "senegal"]):
        for dataset_name, df in datasets.items():
            if year:
                df = df[df["Annee"] == year]
            for col in df.select_dtypes(include="number").columns:
                if col == "Annee":
                    continue
                label = get_indicator_label(col).lower()
                keywords = label.split()
                indicator_words = col.lower().replace("_", " ").split()
                if any(k in question_lower for k in keywords) or any(k in question_lower for k in indicator_words):
                    avg = df[col].mean()
                    return {
                        "answer": f"La moyenne nationale du {get_indicator_label(col).lower()} est de **{avg:,.1f}** en {year or '2024'}.",
                        "data": {"average": round(float(avg), 1), "year": year or 2024},
                        "source": DATASETS_INFO[dataset_name]["source"],
                        "indicator": col,
                        "dataset": dataset_name,
                    }

    if len(regions) >= 2:
        comp = compare_territories(regions[0], regions[1], year or 2024)
        answer_parts = [f"Comparaison **{regions[0]}** vs **{regions[1]}** en {comp['year']} :\n"]
        for ind in comp["indicators"][:6]:
            answer_parts.append(f"- {ind['label']} : {ind['value_a']:,.1f} vs {ind['value_b']:,.1f} ({ind['winner']})")
        return {
            "answer": "\n".join(answer_parts),
            "data": comp,
            "source": "ANSD",
            "indicator": "comparison",
            "dataset": "multiple",
        }

    if regions:
        profile = get_territory_profile(regions[0], year or 2024)
        answer_parts = [f"Profil de **{regions[0]}** en {year or 2024} :\n"]
        for key, info in list(profile["indicators"].items())[:8]:
            answer_parts.append(f"- {info['label']} : {info['value']:,.1f}")
        return {
            "answer": "\n".join(answer_parts),
            "data": profile,
            "source": "ANSD",
            "indicator": "profile",
            "dataset": "multiple",
        }

    return {
        "answer": "Je n'ai pas pu identifier clairement votre question. Essayez par exemple :\n- 'Quelle region a la plus forte population ?'\n- 'Comparaison Dakar vs Thies'\n- 'Quel est le taux de chomage a Kaolack ?'",
        "data": None,
        "source": None,
        "indicator": None,
        "dataset": None,
    }


def get_data_sources() -> list[dict]:
    return [
        {"name": name, "label": info["label"], "description": info["description"], "source": info["source"], "indicators": len(info["indicators"])}
        for name, info in DATASETS_INFO.items()
    ]
