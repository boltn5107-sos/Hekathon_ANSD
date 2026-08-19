import streamlit as st
from src.ai.assistant import answer_question, get_data_sources
from styles import inject_common_css

st.set_page_config(page_title="Assistant IA — SunuData IA", page_icon="\U0001F916", layout="wide")
inject_common_css()

st.markdown("""
<div class="page-header">
    <div class="page-title">Assistant IA SunuData</div>
    <div class="page-subtitle">Posez des questions sur les donnees statistiques du Senegal</div>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("### Sources de donnees")
    sources = get_data_sources()
    for src in sources:
        st.markdown(f"**{src['label']}** — {src['source']}")
        st.caption(src['description'])
    st.divider()
    st.markdown("### Exemples de questions")
    examples = [
        "Quelle region a la plus forte population ?",
        "Quel est le taux de chomage a Dakar ?",
        "Comparaison Dakar vs Thies",
        "Quelle region a le plus fort taux de pauvrete ?",
        "Quel est le taux d'alphabetisation moyen au Senegal ?",
        "Quelle region a la mortalite infantile la plus elevee ?",
    ]
    for ex in examples:
        st.caption(f"- {ex}")

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

for msg in st.session_state.chat_history:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

user_question = st.chat_input("Posez votre question sur les donnees du Senegal...")

if user_question:
    st.session_state.chat_history.append({"role": "user", "content": user_question})
    with st.chat_message("user"):
        st.markdown(user_question)

    with st.chat_message("assistant"):
        with st.spinner("Analyse en cours..."):
            result = answer_question(user_question)
            st.markdown(result["answer"])

            if result.get("source"):
                st.caption(f"Source : {result['source']}")

            if result.get("data") and isinstance(result["data"], dict) and "indicators" in result["data"]:
                import pandas as pd
                comp_data = result["data"]
                if "indicators" in comp_data:
                    df_display = pd.DataFrame(comp_data["indicators"])
                    st.dataframe(df_display, width="stretch", height=300)

    st.session_state.chat_history.append({"role": "assistant", "content": result["answer"]})
