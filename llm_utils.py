import io
import json
import logging

import google.generativeai as genai
import pandas as pd
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)


class DataIssue(BaseModel):
    column: str = Field(..., description="Nom de la colonne concernee")
    issue_type: str = Field(..., description="Type de probleme")
    description: str = Field(..., description="Explication du probleme")
    suggested_action: str = Field(..., description="Action suggeree")


class DataAudit(BaseModel):
    issues: list[DataIssue]


class CodeOutput(BaseModel):
    python_script: str = Field(..., description="Script Python pour nettoyer les donnees")


def configure_genai(api_key: str):
    genai.configure(api_key=api_key)


def analyze_dataframe_local(df: pd.DataFrame) -> list[dict]:
    """Analyse locale sans API — detecte les problemes courants."""
    issues = []

    for col in df.columns:
        series = df[col]

        missing = series.isnull().sum()
        if missing > 0:
            pct = round(missing / len(series) * 100, 1)
            issues.append({
                "column": col,
                "issue_type": "Valeur manquante",
                "description": f"{missing} valeur(s) manquante(s) ({pct}%)",
                "suggested_action": "Remplir ou supprimer",
            })

        if pd.api.types.is_string_dtype(series):
            stripped = series.str.strip()
            if not stripped.equals(series):
                issues.append({
                    "column": col,
                    "issue_type": "Format",
                    "description": "Espaces en debut ou fin de texte",
                    "suggested_action": "str.strip()",
                })

            sample = series.dropna().head(200)
            if len(sample) > 0:
                numeric_count = sample.astype(str).str.match(r"^-?\d+[.,]?\d*$").sum()
                if numeric_count > len(sample) * 0.7:
                    issues.append({
                        "column": col,
                        "issue_type": "Type",
                        "description": f"Colonne texte contenant des nombres ({numeric_count}/{len(sample)} lignes)",
                        "suggested_action": "pd.to_numeric(errors='coerce')",
                    })

                date_patterns = [
                    r"^\d{4}-\d{2}-\d{2}",
                    r"^\d{2}/\d{2}/\d{4}",
                    r"^\d{2}-\d{2}-\d{4}",
                ]
                date_count = sum(sample.astype(str).str.contains(pat).sum() for pat in date_patterns)
                non_date = sample[~sample.astype(str).str.contains("|".join(date_patterns))]
                bad_dates = non_date[non_date.astype(str).str.contains(r"Not a date|TBD|Err|Unknown", case=False)]
                if len(bad_dates) > 0:
                    issues.append({
                        "column": col,
                        "issue_type": "Format",
                        "description": f"{len(bad_dates)} date(s) invalides (Not a date, TBD, etc.)",
                        "suggested_action": "Supprimer ou remplacer par NaT",
                    })
                elif date_count > len(sample) * 0.5:
                    mixed_slash = sample.astype(str).str.contains(r"^\d{2}/\d{2}/\d{4}$").sum()
                    mixed_dash = sample.astype(str).str.contains(r"^\d{4}-\d{2}-\d{2}$").sum()
                    if mixed_slash > 0 and mixed_dash > 0:
                        issues.append({
                            "column": col,
                            "issue_type": "Format",
                            "description": "Formats de date melanges (YYYY-MM-DD et DD/MM/YYYY)",
                            "suggested_action": "Normaliser au format YYYY-MM-DD",
                        })

            price_pattern = sample.astype(str).str.contains(r"[$€,]").sum()
            if price_pattern > len(sample) * 0.3:
                issues.append({
                    "column": col,
                    "issue_type": "Format",
                    "description": f"Prix avec symboles ($, €, virgules) — {price_pattern}/{len(sample)} lignes",
                    "suggested_action": "Supprimer symboles et convertir en nombre",
                })

            if col.lower() in ["product_category", "category", "categorie"]:
                value_counts = series.value_counts()
                close_matches = []
                for v1 in value_counts.index:
                    for v2 in value_counts.index:
                        if v1 != v2 and len(v1) > 3 and len(v2) > 3:
                            if v1.lower().replace(" ", "") == v2.lower().replace(" ", ""):
                                continue
                            common = sum(1 for a, b in zip(v1.lower(), v2.lower()) if a == b)
                            if common >= min(len(v1), len(v2)) * 0.7:
                                close_matches.append((v1, v2))
                if close_matches:
                    issues.append({
                        "column": col,
                        "issue_type": "Incoherence",
                        "description": f"Fautes de frappe detectees : {close_matches[0][0]} vs {close_matches[0][1]}",
                        "suggested_action": "Corriger les fautes de frappe",
                    })

        if pd.api.types.is_numeric_dtype(series):
            q1 = series.quantile(0.25)
            q3 = series.quantile(0.75)
            iqr = q3 - q1
            outliers = ((series < q1 - 1.5 * iqr) | (series > q3 + 1.5 * iqr)).sum()
            if outliers > 0:
                issues.append({
                    "column": col,
                    "issue_type": "Valeur aberrante",
                    "description": f"{outliers} valeur(s) aberrante(s) detectee(s) (hors IQR)",
                    "suggested_action": "Verifier ou supprimer les outliers",
                })

            neg = (series < 0).sum()
            if neg > 0 and col.lower() in ["quantity", "quantite", "amount", "montant", "price", "prix"]:
                issues.append({
                    "column": col,
                    "issue_type": "Incoherence",
                    "description": f"{neg} valeur(s) negative(s) dans une colonne de {col}",
                    "suggested_action": "Verifier les valeurs negatives",
                })

    dup = df.duplicated().sum()
    if dup > 0:
        issues.append({
            "column": "(global)",
            "issue_type": "Doublon",
            "description": f"{dup} ligne(s) en double detectee(s)",
            "suggested_action": "drop_duplicates()",
        })

    return issues


def analyze_dataframe(df: pd.DataFrame, api_key: str = None) -> list[dict]:
    """Analyse avec IA si cle disponible, sinon fallback local."""
    if not api_key:
        return analyze_dataframe_local(df)

    try:
        configure_genai(api_key)
        model = genai.GenerativeModel('gemini-2.5-pro')

        buffer = io.StringIO()
        df.info(buf=buffer)
        info_str = buffer.getvalue()
        head_str = df.head(50).to_markdown()

        prompt = f"""
        Tu es un Expert Data Engineer.
        Audite ce dataset et detecte tous les problemes.

        DATA HEAD:
        {head_str}

        DATA INFO:
        {info_str}

        Detecte :
        1. Types mal detectes (Object au lieu de Date/Float)
        2. Formats invalides (dates, prix avec symboles)
        3. Incoherences (fautes de frappe, doublons)
        4. Valeurs aberrantes

        Retourne le resultat au JSON defini.
        """

        response = model.generate_content(
            prompt,
            generation_config={"response_mime_type": "application/json", "response_schema": DataAudit}
        )
        audit_result = json.loads(response.text)

        if audit_result.get('issues'):
            return audit_result['issues']
        else:
            return analyze_dataframe_local(df)

    except Exception as e:
        logger.error("Erreur API Gemini : %s", e)
        return analyze_dataframe_local(df)


def generate_cleaning_code(df_sample: pd.DataFrame, selected_issues: list[dict], api_key: str = None) -> str:
    """Genere le code de nettoyage avec IA ou en local."""
    if not selected_issues:
        return "print('Aucune action selectionnee.')"

    if not api_key:
        return _generate_local_code(df_sample, selected_issues)

    try:
        configure_genai(api_key)
        model = genai.GenerativeModel('gemini-2.0-flash')

        cols_context = df_sample.dtypes.to_dict()

        prompt = f"""
        Genere un script Python pour nettoyer un dataframe 'df' en appliquant ces actions :
        {json.dumps(selected_issues, indent=2)}

        CONTEXTE COLONNES:
        {cols_context}

        CONSTRAINTES :
        1. Code agissant sur 'df'
        2. Methodes robustes (errors='coerce', regex)
        3. Uniquement pandas, numpy, re
        4. Que du code Python, pas de markdown
        """

        response = model.generate_content(
            prompt,
            generation_config={"response_mime_type": "application/json", "response_schema": CodeOutput}
        )
        return json.loads(response.text)['python_script']
    except Exception as e:
        logger.error("Erreur generation IA : %s", e)
        return _generate_local_code(df_sample, selected_issues)


def _generate_local_code(df: pd.DataFrame, issues: list[dict]) -> str:
    """Genere du code de nettoyage sans IA."""
    lines = ["import pandas as pd", "import numpy as np", "import re", ""]

    for issue in issues:
        col = issue.get("column", "")
        action = issue.get("suggested_action", "")
        issue_type = issue.get("issue_type", "")

        if col == "(global)" and "Doublon" in issue_type:
            lines.append("df = df.drop_duplicates()")
            continue

        if col not in df.columns:
            continue

        if "strip" in action.lower():
            lines.append(f"df['{col}'] = df['{col}'].str.strip()")

        elif "to_numeric" in action.lower():
            lines.append(f"df['{col}'] = pd.to_numeric(df['{col}'].astype(str).str.replace(',', '.').str.replace(r'[^0-9.\\-]', '', regex=True), errors='coerce')")

        elif "prix" in action.lower() or "symbole" in action.lower() or "$" in action:
            lines.append(f"df['{col}'] = df['{col}'].astype(str).str.replace(r'[$€]', '', regex=True).str.replace(',', '.').str.replace(' ', '')")
            lines.append(f"df['{col}'] = pd.to_numeric(df['{col}'], errors='coerce')")

        elif "date" in action.lower() and "NaT" in action:
            lines.append(f"df['{col}'] = pd.to_datetime(df['{col}'], errors='coerce', dayfirst=True)")

        elif "date" in action.lower() and "normaliser" in action.lower():
            lines.append(f"df['{col}'] = pd.to_datetime(df['{col}'], errors='coerce', dayfirst=True)")
            lines.append(f"df['{col}'] = df['{col}'].dt.strftime('%Y-%m-%d')")

        elif "manquante" in issue.get("issue_type", "").lower():
            if pd.api.types.is_numeric_dtype(df[col]):
                lines.append(f"df['{col}'] = df['{col}'].fillna(df['{col}'].median())")
            else:
                lines.append(f"df['{col}'] = df['{col}'].fillna(df['{col}'].mode()[0] if not df['{col}'].mode().empty else 'Inconnu')")

        elif "aberrante" in issue.get("issue_type", "").lower():
            lines.append(f"q1, q3 = df['{col}'].quantile(0.25), df['{col}'].quantile(0.75)")
            lines.append("iqr = q3 - q1")
            lines.append(f"df = df[(df['{col}'] >= q1 - 1.5 * iqr) & (df['{col}'] <= q3 + 1.5 * iqr)]")

        elif "negative" in issue.get("description", "").lower():
            lines.append(f"df['{col}'] = df['{col}'].abs()")

        elif "fautes" in action.lower() or "incoherence" in issue_type.lower():
            lines.append(f"df['{col}'] = df['{col}'].str.strip()")
            if pd.api.types.is_string_dtype(df[col]):
                cats = df[col].value_counts().index.tolist()
                lines.append(f"# Verification des categories : {cats}")

    lines.append("")
    lines.append("# Nettoyage termine")

    return "\n".join(lines)
