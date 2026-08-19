import streamlit as st
import pandas as pd
import plotly.express as px
from src.ingestion.data_loader import load_dataset, get_years, get_indicator_label, DATASETS_INFO
from src.geospatial.senegal_map import create_choropleth, create_map_with_markers
from styles import inject_common_css

st.set_page_config(page_title="Carte du Senegal — SunuData IA", page_icon="\U0001F30D", layout="wide")
inject_common_css()

st.markdown("""
<div class="page-header">
    <div class="page-title">Carte Interactive du Senegal</div>
    <div class="page-subtitle">Visualisation geographique des indicateurs par region</div>
</div>
""", unsafe_allow_html=True)

years = get_years()
all_indicators = {}
indicator_to_dataset = {}
for name, info in DATASETS_INFO.items():
    df = load_dataset(name)
    for col in df.select_dtypes(include="number").columns:
        if col != "Annee":
            all_indicators[col] = info["label"]
            indicator_to_dataset[col] = name

with st.sidebar:
    st.markdown("### Parametres")
    year = st.selectbox("Annee", years, index=len(years) - 1)
    indicator = st.selectbox(
        "Indicateur",
        list(all_indicators.keys()),
        format_func=lambda x: f"{get_indicator_label(x)} ({all_indicators[x]})",
    )
    map_type = st.radio("Type de carte", ["Choropleth", "Points proportionnels"])

st.markdown(f'<div class="section-title">{get_indicator_label(indicator)} — {year}</div>', unsafe_allow_html=True)

dataset_key = indicator_to_dataset.get(indicator)
if dataset_key:
    df = load_dataset(dataset_key)

    if map_type == "Choropleth":
        fig = create_choropleth(df, indicator, year, f"{get_indicator_label(indicator)} ({year})", dataset_key=dataset_key)
    else:
        fig = create_map_with_markers(df, indicator, year, dataset_key=dataset_key)

    st.plotly_chart(fig, width="stretch")

    st.markdown(f'<div class="section-title">Donnees par region ({year})</div>', unsafe_allow_html=True)
    data_year = df[df["Annee"] == year][["Region", indicator]].sort_values(indicator, ascending=False)
    data_year.columns = ["Region", get_indicator_label(indicator)]

    fig_bar = px.bar(
        data_year,
        x=get_indicator_label(indicator),
        y="Region",
        orientation="h",
        color=get_indicator_label(indicator),
        color_continuous_scale="Blues",
    )
    fig_bar.update_layout(height=500, template="plotly_white", showlegend=False)
    st.plotly_chart(fig_bar, width="stretch")

    st.download_button(
        label="Telecharger les donnees de la carte",
        data=data_year.to_csv(index=False).encode("utf-8"),
        file_name=f"sunudata_carte_{indicator}_{year}.csv",
        type="primary",
    )
else:
    st.error("Indicateur non trouve")
