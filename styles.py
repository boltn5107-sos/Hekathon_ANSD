COMMON_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

* {
    font-family: 'Inter', sans-serif;
}

.page-header {
    background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
    padding: 2rem;
    border-radius: 12px;
    color: white;
    margin-bottom: 1.5rem;
}

.page-title {
    font-size: 1.8rem;
    font-weight: 700;
    margin-bottom: 0.25rem;
}

.page-subtitle {
    color: #a0aec0;
    font-size: 0.95rem;
}

.section-title {
    font-size: 1.05rem;
    font-weight: 600;
    color: #2d3748;
    margin: 1.5rem 0 0.75rem 0;
    padding-bottom: 0.4rem;
    border-bottom: 2px solid #e2e8f0;
}

.stat-card {
    background: #f7fafc;
    border: 1px solid #e2e8f0;
    border-radius: 8px;
    padding: 1rem;
    text-align: center;
}

.stat-value {
    font-size: 1.8rem;
    font-weight: 700;
    color: #2d3748;
}

.stat-label {
    font-size: 0.8rem;
    color: #718096;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}

.format-card {
    background: #f7fafc;
    border: 1px solid #e2e8f0;
    border-radius: 8px;
    padding: 1rem;
    text-align: center;
}

.format-ext {
    font-size: 1.1rem;
    font-weight: 700;
    color: #3182ce;
    margin-bottom: 0.25rem;
}

.format-desc {
    font-size: 0.75rem;
    color: #718096;
}

.tech-table {
    width: 100%;
    border-collapse: collapse;
}

.tech-table th {
    background: #edf2f7;
    padding: 0.75rem 1rem;
    text-align: left;
    font-weight: 600;
    color: #2d3748;
    border-bottom: 2px solid #cbd5e0;
}

.tech-table td {
    padding: 0.75rem 1rem;
    border-bottom: 1px solid #e2e8f0;
    color: #4a5568;
}

.tech-badge {
    display: inline-block;
    padding: 2px 8px;
    background: #ebf8ff;
    color: #2b6cb0;
    border-radius: 4px;
    font-size: 0.8rem;
    font-weight: 500;
}

.issue-card {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 8px;
    padding: 1rem;
    margin-bottom: 0.75rem;
    border-left: 4px solid #e2e8f0;
}

.issue-card:hover {
    border-left-color: #3182ce;
}

.issue-type-badge {
    display: inline-block;
    padding: 2px 8px;
    border-radius: 4px;
    font-size: 0.75rem;
    font-weight: 500;
    margin-right: 0.5rem;
}

.badge-format {
    background: #bee3f8;
    color: #2a4365;
}

.badge-type {
    background: #e9d8fd;
    color: #553c9a;
}

.badge-semantic {
    background: #fefcbf;
    color: #744210;
}

.badge-default {
    background: #e2e8f0;
    color: #4a5568;
}

.result-header {
    background: linear-gradient(135deg, #22543d, #276749);
    padding: 1.5rem 2rem;
    border-radius: 12px;
    color: white;
    margin-bottom: 1.5rem;
}
</style>
"""


def inject_common_css():
    """Injecte le CSS commun dans la page Streamlit."""
    import streamlit as st

    st.markdown(COMMON_CSS, unsafe_allow_html=True)
