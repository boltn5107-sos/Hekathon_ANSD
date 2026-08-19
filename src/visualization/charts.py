import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

COLORS = ["#3182ce", "#38a169", "#dd6b20", "#805ad5", "#e53e3e", "#d69e2e", "#319795", "#b83280"]


def plot_evolution(df: pd.DataFrame, indicator: str, title: str = "") -> go.Figure:
    regions = df["Region"].unique()
    fig = go.Figure()
    for i, region in enumerate(sorted(regions)):
        region_data = df[df["Region"] == region].sort_values("Annee")
        fig.add_trace(go.Scatter(
            x=region_data["Annee"],
            y=region_data[indicator],
            name=region,
            mode="lines+markers",
            line=dict(color=COLORS[i % len(COLORS)]),
            marker=dict(size=6),
        ))
    fig.update_layout(
        title=title or f"Evolution de {indicator}",
        xaxis_title="Annee",
        yaxis_title=indicator,
        template="plotly_white",
        height=450,
        legend=dict(orientation="h", yanchor="bottom", y=-0.3),
    )
    return fig


def plot_bar_comparison(df: pd.DataFrame, indicator: str, year: int, title: str = "") -> go.Figure:
    data = df[df["Annee"] == year].sort_values(indicator, ascending=True)
    fig = go.Figure(go.Bar(
        x=data[indicator],
        y=data["Region"],
        orientation="h",
        marker_color="#3182ce",
        text=data[indicator].round(1),
        textposition="outside",
    ))
    fig.update_layout(
        title=title or f"{indicator} en {year}",
        xaxis_title=indicator,
        yaxis_title="",
        template="plotly_white",
        height=max(400, len(data) * 35),
        margin=dict(l=120),
    )
    return fig


def plot_regional_map_data(df: pd.DataFrame, indicator: str, year: int) -> pd.DataFrame:
    data = df[df["Annee"] == year][["Region", indicator]].copy()
    data = data.rename(columns={indicator: "value"})
    return data


def plot_radar(df: pd.DataFrame, indicators: list[str], region: str, year: int) -> go.Figure:
    data = df[(df["Region"] == region) & (df["Annee"] == year)]
    if data.empty:
        fig = go.Figure()
        fig.update_layout(title="Aucune donnee")
        return fig

    values = []
    for ind in indicators:
        if ind in data.columns:
            val = data[ind].values[0]
            max_val = df[ind].max()
            if max_val > 0:
                values.append(round(val / max_val * 100, 1))
            else:
                values.append(0)
        else:
            values.append(0)

    values.append(values[0])
    labels = [ind.replace("_", " ").replace("Taux ", "").replace("Nombre ", "") for ind in indicators]
    labels.append(labels[0])

    fig = go.Figure(go.Scatterpolar(
        r=values,
        theta=labels,
        fill="toself",
        name=region,
        line_color="#3182ce",
    ))
    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
        title=f"Profil de {region} ({year})",
        template="plotly_white",
        height=400,
    )
    return fig


def plot_quality_gauge(score: float) -> go.Figure:
    if score >= 80:
        color = "#38a169"
    elif score >= 60:
        color = "#dd6b20"
    else:
        color = "#e53e3e"

    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        number={"suffix": "%", "font": {"size": 36}},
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
    fig.update_layout(height=250, margin=dict(t=30, b=10, l=30, r=30))
    return fig


def plot_treemap(df: pd.DataFrame, indicator: str, year: int) -> go.Figure:
    data = df[df["Annee"] == year].copy()
    fig = px.treemap(
        data,
        path=["Region"],
        values=indicator,
        color=indicator,
        color_continuous_scale="Blues",
        title=f"{indicator} par region ({year})",
    )
    fig.update_layout(height=500, template="plotly_white")
    return fig


def plot_multi_indicators(df: pd.DataFrame, indicators: list[str], year: int) -> go.Figure:
    data = df[df["Annee"] == year].sort_values("Region")
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=[ind.replace("_", " ") for ind in indicators[:4]],
        vertical_spacing=0.12,
        horizontal_spacing=0.1,
    )
    for i, ind in enumerate(indicators[:4]):
        row = i // 2 + 1
        col = i % 2 + 1
        fig.add_trace(
            go.Bar(x=data["Region"], y=data[ind], name=ind, marker_color=COLORS[i % len(COLORS)]),
            row=row, col=col,
        )
    fig.update_layout(height=600, template="plotly_white", showlegend=False)
    fig.update_xaxes(tickangle=-45)
    return fig
