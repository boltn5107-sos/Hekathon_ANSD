import streamlit as st
import pandas as pd
from datetime import datetime
from src.ingestion.data_loader import get_regions, get_years, get_indicator_label, load_dataset, DATASETS_INFO
from src.analysis.territory import get_territory_profile, compare_territories
from styles import inject_common_css

st.set_page_config(page_title="Rapports — SunuData IA", page_icon="\U0001F4C4", layout="wide")
inject_common_css()

st.markdown("""
<div class="page-header">
    <div class="page-title">Generateur de Rapports</div>
    <div class="page-subtitle">Generez des rapports statistiques automatiques</div>
</div>
""", unsafe_allow_html=True)

regions = get_regions()
years = get_years()

with st.sidebar:
    st.markdown("### Parametres du rapport")
    report_type = st.radio("Type de rapport", ["Fiche regionale", "Comparaison territoriale"])
    region = st.selectbox("Region", regions)
    year = st.selectbox("Annee", years, index=len(years) - 1)

if report_type == "Fiche regionale":
    st.markdown(f'<div class="section-title">Rapport : {region} ({year})</div>', unsafe_allow_html=True)

    profile = get_territory_profile(region, year)

    report_md = f"""# Rapport Statistique — {region} ({year})

**Genere le :** {datetime.now().strftime('%d/%m/%Y %H:%M')}

## Indicateurs cles

"""
    datasets_groups = {}
    for key, info in profile["indicators"].items():
        ds = info["dataset"]
        if ds not in datasets_groups:
            datasets_groups[ds] = {}
        datasets_groups[ds][key] = info

    for ds_name, indicators in datasets_groups.items():
        report_md += f"### {ds_name.title()}\n\n"
        report_md += "| Indicateur | Valeur |\n|---|---|\n"
        for key, info in indicators.items():
            report_md += f"| {info['label']} | {info['value']:,.1f} |\n"
        report_md += "\n"

    report_md += f"\n**Sources :** ANSD — Agence Nationale de la Statistique et de la Demographie\n"

    st.markdown(report_md)

    st.download_button(
        label="Telecharger en Markdown",
        data=report_md.encode("utf-8"),
        file_name=f"rapport_{region}_{year}.md",
        type="primary",
    )

    csv_data = pd.DataFrame([
        {"Indicateur": info["label"], "Valeur": info["value"], "Dataset": info["dataset"]}
        for info in profile["indicators"].values()
    ])
    st.download_button(
        label="Telecharger en CSV",
        data=csv_data.to_csv(index=False).encode("utf-8"),
        file_name=f"rapport_{region}_{year}.csv",
        type="secondary",
    )

else:
    region_b = st.selectbox("Region B", [r for r in regions if r != region], index=1 if len(regions) > 1 else 0)

    st.markdown(f'<div class="section-title">Comparaison : {region} vs {region_b} ({year})</div>', unsafe_allow_html=True)

    comparison = compare_territories(region, region_b, year)

    report_md = f"""# Rapport de Comparaison — {region} vs {region_b} ({year})

**Genere le :** {datetime.now().strftime('%d/%m/%Y %H:%M')}

## Comparaison des indicateurs

| Indicateur | {region} | {region_b} | Difference % | Avantage |
|---|---|---|---|---|
"""
    for ind in comparison["indicators"]:
        report_md += f"| {ind['label']} | {ind['value_a']:,.1f} | {ind['value_b']:,.1f} | {ind['difference_pct']:+.1f}% | {ind['winner']} |\n"

    winner_a = sum(1 for ind in comparison["indicators"] if ind["winner"] == region)
    winner_b = sum(1 for ind in comparison["indicators"] if ind["winner"] == region_b)

    report_md += f"""
## Synthese

- **{region}** : {winner_a} avantages sur {len(comparison['indicators'])} indicateurs
- **{region_b}** : {winner_b} avantages sur {len(comparison['indicators'])} indicateurs

**Sources :** ANSD — Agence Nationale de la Statistique et de la Demographie
"""
    st.markdown(report_md)

    st.download_button(
        label="Telecharger en Markdown",
        data=report_md.encode("utf-8"),
        file_name=f"comparaison_{region}_vs_{region_b}_{year}.md",
        type="primary",
    )

    st.download_button(
        label="Telecharger en CSV",
        data=pd.DataFrame(comparison["indicators"]).to_csv(index=False).encode("utf-8"),
        file_name=f"comparaison_{region}_vs_{region_b}_{year}.csv",
        type="secondary",
    )
