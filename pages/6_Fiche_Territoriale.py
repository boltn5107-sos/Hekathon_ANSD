import streamlit as st
from src.ingestion.data_loader import get_regions, get_years, get_indicator_label, load_dataset, DATASETS_INFO
from src.analysis.territory import get_territory_profile
from src.visualization.charts import plot_radar, plot_evolution
from src.geospatial.senegal_map import REGION_CENTERS
from styles import inject_common_css

st.set_page_config(page_title="Fiche Territoriale — SunuData IA", page_icon="\U0001F4CB", layout="wide")
inject_common_css()

st.markdown("""
<div class="page-header">
    <div class="page-title">Fiche Statistique Territoriale</div>
    <div class="page-subtitle">Profil complet d'une region du Senegal</div>
</div>
""", unsafe_allow_html=True)

regions = get_regions()
years = get_years()

with st.sidebar:
    region = st.selectbox("Selectionner une region", regions)
    year = st.selectbox("Annee", years, index=len(years) - 1)

profile = get_territory_profile(region, year)

st.markdown(f'<div class="section-title">{region}</div>', unsafe_allow_html=True)

if region in REGION_CENTERS:
    center = REGION_CENTERS[region]
    st.caption(f"Position : {center['lat']:.2f}N, {center['lon']:.2f}W")

indicators = profile["indicators"]

key_indicators = [
    ("population", ["Population_Totale", "Taux_Urbanisation"]),
    ("demographie", ["Taux_Natalite", "Taux_Mortalite", "Croissance_Naturelle"]),
    ("education", ["Taux_Alphabetisation", "Taux_Scolarisation_Primaire"]),
    ("sante", ["Taux_Mortalite_Infantile", "Taux_Couverture_Vaccinale", "Taux_Acces_Eau_Potable"]),
    ("economie", ["PIB_Regional_Milliards_FCFA", "Taux_Chomage", "Taux_Pauvrete"]),
]

for ds_name, indicator_list in key_indicators:
    st.markdown(f'<div class="section-title">{ds_name.title()}</div>', unsafe_allow_html=True)
    cols = st.columns(len(indicator_list))
    for i, ind_key in enumerate(indicator_list):
        with cols[i]:
            info = indicators.get(ind_key, {})
            if info:
                val = info["value"]
                label = info["label"]
                if "Population" in ind_key:
                    st.metric(label, f"{val:,.0f}")
                else:
                    st.metric(label, f"{val:,.1f}")

st.markdown(f'<div class="section-title">Profil radar ({year})</div>', unsafe_allow_html=True)
radar_indicators = ["Taux_Natalite", "Taux_Mortalite", "Taux_Alphabetisation", "Taux_Chomage", "Taux_Pauvrete"]
available_radar = [ind for ind in radar_indicators if ind in indicators]

if available_radar:
    df_all = load_dataset("demographie")
    for ds in ["education", "economie"]:
        df_ds = load_dataset(ds)
        df_all = df_all.merge(df_ds, on=["Region", "Annee"], how="outer", suffixes=("", f"_{ds}"))

    fig_radar = plot_radar(df_all, available_radar, region, year)
    st.plotly_chart(fig_radar, width="stretch")
else:
    st.info("Pas assez d'indicateurs pour le radar")

st.markdown(f'<div class="section-title">Evolution dans le temps</div>', unsafe_allow_html=True)
evolution_indicators = ["Population_Totale", "Taux_Alphabetisation", "Taux_Chomage"]
selected_evol = st.multiselect("Indicateurs a afficher", evolution_indicators, default=["Population_Totale"])

for ind in selected_evol:
    for ds, info in DATASETS_INFO.items():
        if ind in info["indicators"]:
            df_evol = load_dataset(ds)
            df_region = df_evol[df_evol["Region"] == region]
            fig_evol = plot_evolution(df_region, ind, f"{get_indicator_label(ind)} - {region}")
            st.plotly_chart(fig_evol, width="stretch")
            break
