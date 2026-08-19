import streamlit as st
from styles import inject_common_css

st.set_page_config(
    page_title="SunuData IA",
    page_icon="\U0001F4CA",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_common_css()

st.markdown("""
<style>
.hero-section {
    background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
    padding: 3rem 2rem;
    border-radius: 12px;
    color: white;
    margin-bottom: 2rem;
    text-align: center;
}
.hero-title {
    font-size: 2.8rem;
    font-weight: 700;
    margin-bottom: 0.5rem;
    color: #ffffff;
}
.hero-subtitle {
    font-size: 1.1rem;
    color: #a0aec0;
    margin-bottom: 0;
}
.feature-card {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 10px;
    padding: 1.5rem;
    height: 180px;
    transition: all 0.3s ease;
    box-shadow: 0 1px 3px rgba(0,0,0,0.08);
}
.feature-card:hover {
    border-color: #3182ce;
    box-shadow: 0 4px 12px rgba(49, 130, 206, 0.15);
    transform: translateY(-2px);
}
.feature-icon {
    width: 48px;
    height: 48px;
    background: linear-gradient(135deg, #3182ce, #2c5282);
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    margin-bottom: 1rem;
}
.feature-icon svg { width: 24px; height: 24px; fill: white; }
.feature-title { font-size: 1rem; font-weight: 600; color: #1a202c; margin-bottom: 0.5rem; }
.feature-desc { font-size: 0.85rem; color: #718096; line-height: 1.5; }
.step-number {
    width: 36px; height: 36px; background: #edf2f7; border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-weight: 600; color: #2d3748; font-size: 0.9rem;
}
.section-header {
    font-size: 1.1rem; font-weight: 600; color: #2d3748;
    margin-bottom: 1rem; padding-bottom: 0.5rem; border-bottom: 2px solid #e2e8f0;
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero-section">
    <h1 class="hero-title">SunuData IA</h1>
    <p class="hero-subtitle">Plateforme intelligente de valorisation des donnees statistiques du Senegal</p>
</div>
""", unsafe_allow_html=True)

st.markdown("""
<div class="section-header">Fonctionnalites principales</div>
""", unsafe_allow_html=True)

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
    <div class="feature-card">
        <div class="feature-icon">
            <svg viewBox="0 0 24 24"><path d="M3 13h8V3H3v10zm0 8h8v-6H3v6zm10 0h8V11h-8v10zm0-18v6h8V3h-8z"/></svg>
        </div>
        <div class="feature-title">Data Explorer</div>
        <div class="feature-desc">Explorez les donnees ANSD par region, periode et indicateur avec des tableaux interactifs.</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="feature-card">
        <div class="feature-icon">
            <svg viewBox="0 0 24 24"><path d="M12 2C8.13 2 5 5.13 5 9c0 5.25 7 13 7 13s7-7.75 7-13c0-3.87-3.13-7-7-7zm0 9.5c-1.38 0-2.5-1.12-2.5-2.5s1.12-2.5 2.5-2.5 2.5 1.12 2.5 2.5-1.12 2.5-2.5 2.5z"/></svg>
        </div>
        <div class="feature-title">Carte Interactive</div>
        <div class="feature-desc">Visualisez les indicateurs sur la carte du Senegal avec navigation region par region.</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
    <div class="feature-card">
        <div class="feature-icon">
            <svg viewBox="0 0 24 24"><path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 15l-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z"/></svg>
        </div>
        <div class="feature-title">Assistant IA</div>
        <div class="feature-desc">Posez des questions en langage naturel et obtenez des reponses basees sur les donnees officielles.</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

col1b, col2b, col3b = st.columns(3)

with col1b:
    st.markdown("""
    <div class="feature-card">
        <div class="feature-icon">
            <svg viewBox="0 0 24 24"><path d="M16 6l2.29 2.29-4.88 4.88-4-4L2 16.59 3.41 18l6-6 4 4 6.3-6.29L22 12V6z"/></svg>
        </div>
        <div class="feature-title">Visualisations</div>
        <div class="feature-desc">Graphiques interactifs, courbes d'evolution, comparaisons et diagrammes dynamiques.</div>
    </div>
    """, unsafe_allow_html=True)

with col2b:
    st.markdown("""
    <div class="feature-card">
        <div class="feature-icon">
            <svg viewBox="0 0 24 24"><path d="M19 3H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2zM9 17H7v-7h2v7zm4 0h-2V7h2v10zm4 0h-2v-4h2v4z"/></svg>
        </div>
        <div class="feature-title">Fiche Territoriale</div>
        <div class="feature-desc">Obtenez une fiche complete pour chaque region avec tendances et comparaisons.</div>
    </div>
    """, unsafe_allow_html=True)

with col3b:
    st.markdown("""
    <div class="feature-card">
        <div class="feature-icon">
            <svg viewBox="0 0 24 24"><path d="M14 2H6c-1.1 0-1.99.9-1.99 2L4 20c0 1.1.89 2 1.99 2H18c1.1 0 2-.9 2-2V8l-6-6zm2 16H8v-2h8v2zm0-4H8v-2h8v2zm-3-5V3.5L18.5 9H13z"/></svg>
        </div>
        <div class="feature-title">Rapports</div>
        <div class="feature-desc">Generez des rapports statistiques au format PDF ou CSV avec graphiques et sources.</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

st.markdown("""
<div class="section-header">Comment ca marche</div>
""", unsafe_allow_html=True)

steps = [
    ("1", "Explorez les jeux de donnees ANSD disponibles"),
    ("2", "Visualisez les indicateurs sur la carte interactive"),
    ("3", "Comparez les territoires entre eux"),
    ("4", "Posez des questions a l'assistant IA"),
    ("5", "Generez des rapports et telechargez les donnees"),
]

for num, desc in steps:
    st.markdown(f"""
    <div style="display: flex; align-items: center; gap: 1rem; margin-bottom: 0.75rem;">
        <div class="step-number">{num}</div>
        <div style="color: #4a5568; font-size: 0.95rem;">{desc}</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

col1c, col2c, col3c, col4c = st.columns(4)

with col1c:
    if st.button("Explorer les donnees", type="primary", width="stretch"):
        st.switch_page("pages/1_Data_Explorer.py")

with col2c:
    if st.button("Dashboard", type="secondary", width="stretch"):
        st.switch_page("pages/2_Dashboard.py")

with col3c:
    if st.button("Carte du Senegal", type="secondary", width="stretch"):
        st.switch_page("pages/3_Carte_Senegal.py")

with col4c:
    if st.button("Assistant IA", type="secondary", width="stretch"):
        st.switch_page("pages/5_Assistant_IA.py")

st.markdown("<br>", unsafe_allow_html=True)
st.caption("SunuData IA v1.0 — Transformez les donnees du Senegal en decisions eclairees")
