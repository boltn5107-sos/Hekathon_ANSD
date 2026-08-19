
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def plot_missing_values(df: pd.DataFrame) -> go.Figure:
    """Genere un barplot des valeurs manquantes par colonne."""
    missing = df.isnull().sum()
    missing = missing[missing > 0].sort_values(ascending=False)

    if missing.empty:
        fig = go.Figure()
        fig.update_layout(
            template="plotly_white",
            height=300,
            annotations=[{"text": "Aucune valeur manquante", "showarrow": False, "font": {"size": 16, "color": "#22543d"}}],
        )
        return fig

    colors = ["#3182ce" if v < len(df) * 0.1 else "#e53e3e" if v < len(df) * 0.3 else "#dd6b20" for v in missing.values]

    fig = go.Figure(data=[go.Bar(
        x=missing.index,
        y=missing.values,
        marker_color=colors,
        text=missing.values,
        textposition="outside",
    )])
    fig.update_layout(
        template="plotly_white",
        height=350,
        xaxis_title="",
        yaxis_title="Nombre de valeurs manquantes",
        showlegend=False,
    )
    return fig


def plot_column_distribution(df: pd.DataFrame, col: str) -> go.Figure:
    """Genere un histogramme ou barplot pour une colonne."""
    series = df[col].dropna()

    if pd.api.types.is_numeric_dtype(series):
        fig = px.histogram(
            x=series,
            nbins=30,
            color_discrete_sequence=["#3182ce"],
            template="plotly_white",
        )
        fig.update_layout(
            height=300,
            xaxis_title=col,
            yaxis_title="Frequence",
            showlegend=False,
        )
    else:
        value_counts = series.value_counts().head(15)
        fig = go.Figure(data=[go.Bar(
            x=value_counts.index.astype(str),
            y=value_counts.values,
            marker_color="#3182ce",
            text=value_counts.values,
            textposition="outside",
        )])
        fig.update_layout(
            height=300,
            xaxis_title="",
            yaxis_title="Frequence",
            xaxis_tickangle=-45,
            showlegend=False,
        )
    return fig


def plot_correlation_matrix(df: pd.DataFrame) -> go.Figure | None:
    """Genere une matrice de correlation pour les colonnes numeriques."""
    numeric_df = df.select_dtypes(include=[np.number])
    if numeric_df.shape[1] < 2:
        return None

    corr = numeric_df.corr()

    fig = go.Figure(data=go.Heatmap(
        z=corr.values,
        x=corr.columns,
        y=corr.index,
        colorscale="RdBu_r",
        zmin=-1,
        zmax=1,
        text=corr.values.round(2),
        texttemplate="%{text}",
        textfont={"size": 11},
    ))
    fig.update_layout(
        template="plotly_white",
        height=450,
        width=600,
        title="Matrice de correlation",
        title_x=0.5,
    )
    return fig


def plot_boxplots(df: pd.DataFrame) -> go.Figure:
    """Genere des boxplots pour toutes les colonnes numeriques."""
    numeric_df = df.select_dtypes(include=[np.number])
    if numeric_df.empty:
        fig = go.Figure()
        fig.update_layout(template="plotly_white", height=300, annotations=[{"text": "Aucune colonne numerique", "showarrow": False}])
        return fig

    cols_to_plot = numeric_df.columns[:8]
    cols_normalized = []
    for col in cols_to_plot:
        s = numeric_df[col].dropna()
        if s.std() > 0:
            cols_normalized.append((col, (s - s.mean()) / s.std()))
        else:
            cols_normalized.append((col, s))

    fig = go.Figure()
    for col, vals in cols_normalized:
        fig.add_trace(go.Box(y=vals, name=col, boxmean=True))

    fig.update_layout(
        template="plotly_white",
        height=400,
        yaxis_title="Valeur (normalisee)",
        showlegend=False,
    )
    return fig


def plot_data_types(df: pd.DataFrame) -> go.Figure:
    """Genere un pie chart de la repartition des types de donnees."""
    dtype_counts = df.dtypes.value_counts()
    dtype_labels = {
        "int64": "Entier",
        "float64": "Decimale",
        "object": "Texte",
        "bool": "Booleen",
        "datetime64[ns]": "Date/Heure",
        "category": "Categorie",
    }
    labels = [dtype_labels.get(str(dt), str(dt)) for dt in dtype_counts.index]

    colors = ["#3182ce", "#38a169", "#dd6b20", "#805ad5", "#e53e3e", "#718096"]

    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=dtype_counts.values,
        marker=dict(colors=colors[:len(labels)]),
        hole=0.4,
        textinfo="label+value",
        textposition="outside",
    )])
    fig.update_layout(
        template="plotly_white",
        height=350,
        showlegend=False,
        title="Repartition des types de donnees",
        title_x=0.5,
    )
    return fig


def plot_missing_heatmap(df: pd.DataFrame) -> go.Figure:
    """Genere une heatmap des valeurs manquantes."""
    cols_with_missing = [col for col in df.columns if df[col].isnull().any()]

    if not cols_with_missing:
        fig = go.Figure()
        fig.update_layout(
            template="plotly_white",
            height=300,
            annotations=[{"text": "Aucune valeur manquante", "showarrow": False, "font": {"size": 16, "color": "#22543d"}}],
        )
        return fig

    sample_size = min(100, len(df))
    missing_matrix = df[cols_with_missing].head(sample_size).isnull().astype(int)

    fig = go.Figure(data=go.Heatmap(
        z=missing_matrix.values,
        x=missing_matrix.columns,
        y=list(range(sample_size)),
        colorscale=[[0, "#f7fafc"], [1, "#e53e3e"]],
        showscale=False,
    ))
    fig.update_layout(
        template="plotly_white",
        height=max(300, sample_size * 4),
        xaxis_title="",
        yaxis_title="Lignes",
        title=f"Valeurs manquantes (premières {sample_size} lignes)",
        title_x=0.5,
    )
    return fig


def plot_quality_gauge(score: float) -> go.Figure:
    """Genere un gauge chart pour le score de qualite."""
    if score >= 80:
        color = "#38a169"
    elif score >= 60:
        color = "#dd6b20"
    else:
        color = "#e53e3e"

    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        number={"suffix": "/100", "font": {"size": 28}},
        gauge={
            "axis": {"range": [0, 100], "tickwidth": 1},
            "bar": {"color": color},
            "steps": [
                {"range": [0, 40], "color": "#fed7d7"},
                {"range": [40, 70], "color": "#fefcbf"},
                {"range": [70, 100], "color": "#c6f6d5"},
            ],
            "threshold": {
                "line": {"color": "#2d3748", "width": 2},
                "thickness": 0.75,
                "value": score,
            },
        },
    ))
    fig.update_layout(
        height=250,
        margin=dict(t=30, b=10, l=30, r=30),
    )
    return fig
