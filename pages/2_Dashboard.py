import streamlit as st
import pandas as pd
from src.ingestion.data_loader import load_dataset, get_years, get_indicator_label, DATASETS_INFO
from src.analysis.territory import get_national_summary
from src.visualization.charts import plot_quality_gauge
from src.cleaning.pipeline import compute_data_quality_score
from styles import inject_common_css

st.set_page_config(page_title="Dashboard — SunuData IA", page_icon="\U0001F4CA", layout="wide")
inject_common_css()

st.markdown("""
<div class="page-header">
    <div class="page-title">Dashboard National</div>
    <div class="page-subtitle">Vue d'ensemble des indicateurs du Senegal</div>
</div>
""", unsafe_allow_html=True)

years = get_years()
with st.sidebar:
    year = st.selectbox("Annee", years, index=len(years) - 1)

summary = get_national_summary(year)

st.markdown(f'<div class="section-title">Indicateurs cles ({year})</div>', unsafe_allow_html=True)

col1, col2, col3, col4 = st.columns(4)
with col1:
    total_pop = summary["totals"].get("Population totale", 0)
    st.metric("Population totale", f"{total_pop:,.0f}")
with col2:
    avg_chomage = summary["averages"].get("Taux de chomage (%)", 0)
    st.metric("Taux chomage moyen", f"{avg_chomage:.1f}%")
with col3:
    avg_alpha = summary["averages"].get("Taux d'alphabetisation (%)", 0)
    st.metric("Alphabetisation moyenne", f"{avg_alpha:.1f}%")
with col4:
    avg_pauvrete = summary["averages"].get("Taux de pauvrete (%)", 0)
    st.metric("Pauvrete moyenne", f"{avg_pauvrete:.1f}%")

st.markdown('<div class="section-title">Score de qualite des donnees</div>', unsafe_allow_html=True)

all_data = []
for ds_name in DATASETS_INFO:
    df = load_dataset(ds_name)
    df_year = df[df["Annee"] == year]
    all_data.append(df_year)

combined = pd.concat(all_data, ignore_index=True)
quality = compute_data_quality_score(combined)

col_gauge, col_details = st.columns([1, 2])
with col_gauge:
    st.plotly_chart(plot_quality_gauge(quality["score"]), width="stretch")
with col_details:
    d = quality["details"]
    c1, c2, c3 = st.columns(3)
    with c1:
        st.metric("Completude", f"{d['completeness']}%")
    with c2:
        st.metric("Unicite", f"{d['uniqueness']}%")
    with c3:
        st.metric("Cohérence types", f"{d['type_consistency']}%")
    c4, c5 = st.columns(2)
    with c4:
        st.metric("Cellules manquantes", d["missing_cells"])
    with c5:
        st.metric("Lignes en double", d["duplicate_rows"])

st.markdown(f'<div class="section-title">Resume national ({year})</div>', unsafe_allow_html=True)

if summary["min_max"]:
    comparison_data = []
    for label, info in summary["min_max"].items():
        comparison_data.append({
            "Indicateur": label,
            "Moyenne": summary["averages"].get(label, "-"),
            "Minimum": f"{info['min']} ({info['min_region']})",
            "Maximum": f"{info['max']} ({info['max_region']})",
        })
    st.dataframe(pd.DataFrame(comparison_data), width="stretch", height=500)

st.markdown(f'<div class="section-title">Indicateurs par region ({year})</div>', unsafe_allow_html=True)
pop_df = load_dataset("population")
pop_year = pop_df[pop_df["Annee"] == year]

if not pop_year.empty:
    import plotly.express as px
    fig = px.bar(
        pop_year.sort_values("Population_Totale", ascending=True),
        x="Population_Totale", y="Region", orientation="h",
        color="Population_Totale", color_continuous_scale="Blues",
        title=f"Population par region ({year})",
    )
    fig.update_layout(height=500, template="plotly_white")
    st.plotly_chart(fig, width="stretch")
