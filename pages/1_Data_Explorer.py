import streamlit as st
from src.ingestion.data_loader import get_available_datasets, load_dataset, get_regions, get_years, get_indicator_label
from src.cleaning.pipeline import compute_data_quality_score
from styles import inject_common_css

st.set_page_config(page_title="Data Explorer — SunuData IA", page_icon="\U0001F4CA", layout="wide")
inject_common_css()

st.markdown("""
<div class="page-header">
    <div class="page-title">Data Explorer</div>
    <div class="page-subtitle">Explorez les jeux de donnees ANSD</div>
</div>
""", unsafe_allow_html=True)

datasets_info = get_available_datasets()

with st.sidebar:
    st.markdown("### Filtres")
    dataset_choice = st.selectbox("Jeu de donnees", list(datasets_info.keys()), format_func=lambda x: datasets_info[x]["label"])
    regions = get_regions()
    years = get_years()
    selected_regions = st.multiselect("Regions", regions, default=regions[:3])
    selected_years = st.slider("Periode", min(years), max(years), (min(years), max(years)))

if dataset_choice:
    info = datasets_info[dataset_choice]
    st.markdown(f'<div class="section-title">{info["label"]}</div>', unsafe_allow_html=True)
    st.caption(info["description"])
    st.caption(f"Source : {info['source']}")

    df = load_dataset(dataset_choice)

    if selected_regions:
        df = df[df["Region"].isin(selected_regions)]
    df = df[(df["Annee"] >= selected_years[0]) & (df["Annee"] <= selected_years[1])]

    quality = compute_data_quality_score(df)
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Lignes", df.shape[0])
    with col2:
        st.metric("Colonnes", df.shape[1])
    with col3:
        st.metric("Score qualite", f"{quality['score']}%")
    with col4:
        st.metric("Regions", df["Region"].nunique())

    st.markdown('<div class="section-title">Donnees</div>', unsafe_allow_html=True)
    display_df = df.copy()
    for col in display_df.select_dtypes(include="number").columns:
        if "Population" in col:
            display_df[col] = display_df[col].apply(lambda x: f"{x:,.0f}")
    st.dataframe(display_df, width="stretch", height=400)

    st.markdown('<div class="section-title">Indicateurs disponibles</div>', unsafe_allow_html=True)
    indicators = [col for col in df.select_dtypes(include="number").columns if col != "Annee"]
    indicator_labels = {ind: get_indicator_label(ind) for ind in indicators}

    selected_indicator = st.selectbox("Choisir un indicateur", indicators, format_func=lambda x: indicator_labels.get(x, x))

    if selected_indicator:
        from src.visualization.charts import plot_evolution, plot_bar_comparison
        import plotly.express as px

        col_a, col_b = st.columns(2)
        with col_a:
            st.plotly_chart(plot_evolution(df, selected_indicator, f"Evolution de {indicator_labels.get(selected_indicator, selected_indicator)}"), width="stretch")
        with col_b:
            latest_year = df["Annee"].max()
            st.plotly_chart(plot_bar_comparison(df, selected_indicator, latest_year, f"{indicator_labels.get(selected_indicator, selected_indicator)} ({latest_year})"), width="stretch")

    st.download_button(
        label="Telecharger les donnees (CSV)",
        data=df.to_csv(index=False).encode("utf-8"),
        file_name=f"sunudata_{dataset_choice}.csv",
        type="primary",
    )
