import streamlit as st
from src.ingestion.data_loader import get_regions, get_years, get_indicator_label
from src.analysis.territory import compare_territories
from styles import inject_common_css

st.set_page_config(page_title="Comparateur — SunuData IA", page_icon="\U00002696", layout="wide")
inject_common_css()

st.markdown("""
<div class="page-header">
    <div class="page-title">Comparateur Territorial</div>
    <div class="page-subtitle">Comparez les indicateurs entre deux regions</div>
</div>
""", unsafe_allow_html=True)

regions = get_regions()
years = get_years()

with st.sidebar:
    st.markdown("### Selection")
    region_a = st.selectbox("Region A", regions, index=0)
    region_b = st.selectbox("Region B", regions, index=1 if len(regions) > 1 else 0)
    year = st.selectbox("Annee", years, index=len(years) - 1)

if region_a == region_b:
    st.warning("Veuillez selectionner deux regions differentes.")
    st.stop()

comparison = compare_territories(region_a, region_b, year)

st.markdown(f'<div class="section-title">{region_a} vs {region_b} ({year})</div>', unsafe_allow_html=True)

import plotly.graph_objects as go
from plotly.subplots import make_subplots

indicators = comparison["indicators"]
datasets_groups = {}
for ind in indicators:
    ds = ind["dataset"]
    if ds not in datasets_groups:
        datasets_groups[ds] = []
    datasets_groups[ds].append(ind)

for ds_name, ds_indicators in datasets_groups.items():
    st.markdown(f'<div class="section-title">{ds_name.title()}</div>', unsafe_allow_html=True)

    import pandas as pd
    df_comp = pd.DataFrame([{
        "Indicateur": ind["label"],
        region_a: ind["value_a"],
        region_b: ind["value_b"],
        "Difference %": ind["difference_pct"],
        "Avantage": ind["winner"],
    } for ind in ds_indicators])

    st.dataframe(df_comp.style.highlight_max(axis=1, subset=[region_a, region_b]), width="stretch")

    fig = make_subplots(rows=1, cols=len(ds_indicators), subplot_titles=[ind["label"][:20] for ind in ds_indicators])
    for i, ind in enumerate(ds_indicators):
        fig.add_trace(
            go.Bar(x=[region_a, region_b], y=[ind["value_a"], ind["value_b"]], name=ind["label"][:15], marker_color=["#3182ce", "#38a169"]),
            row=1, col=i + 1,
        )
    fig.update_layout(height=400, template="plotly_white", showlegend=False)
    fig.update_xaxes(tickangle=-45)
    st.plotly_chart(fig, width="stretch")

st.markdown(f'<div class="section-title">Synthese</div>', unsafe_allow_html=True)

winner_a = sum(1 for ind in indicators if ind["winner"] == region_a)
winner_b = sum(1 for ind in indicators if ind["winner"] == region_b)

col1, col2 = st.columns(2)
with col1:
    st.metric(f"{region_a} - Avantages", f"{winner_a}/{len(indicators)}")
with col2:
    st.metric(f"{region_b} - Avantages", f"{winner_b}/{len(indicators)}")

if winner_a > winner_b:
    st.success(f"{region_a} a un avantage sur {winner_a} indicateurs sur {len(indicators)}.")
elif winner_b > winner_a:
    st.success(f"{region_b} a un avantage sur {winner_b} indicateurs sur {len(indicators)}.")
else:
    st.info("Les deux regions sont equivalentes sur la plupart des indicateurs.")

st.download_button(
    label="Telecharger la comparaison (CSV)",
    data=pd.DataFrame(indicators).to_csv(index=False).encode("utf-8"),
    file_name=f"comparaison_{region_a}_vs_{region_b}_{year}.csv",
    type="primary",
)
