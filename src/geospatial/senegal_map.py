import json
import os

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

_GEOJSON_PATH = os.path.join(
    os.path.dirname(__file__), "..", "..", "data", "geojson", "senegal_regions.geojson"
)


def _load_geojson() -> dict:
    with open(_GEOJSON_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


SENEGAL_REGIONS_GEOJSON = _load_geojson()

REGION_CENTERS = {
    "Dakar": {"lat": 14.72, "lon": -17.47},
    "Thies": {"lat": 14.79, "lon": -16.92},
    "Saint-Louis": {"lat": 16.03, "lon": -16.48},
    "Diourbel": {"lat": 14.65, "lon": -16.23},
    "Louga": {"lat": 15.62, "lon": -16.22},
    "Fatick": {"lat": 14.37, "lon": -16.42},
    "Kaffrine": {"lat": 14.15, "lon": -15.58},
    "Kaolack": {"lat": 14.18, "lon": -16.08},
    "Kolda": {"lat": 12.90, "lon": -14.93},
    "Ziguinchor": {"lat": 12.57, "lon": -16.28},
    "Sedhiou": {"lat": 12.70, "lon": -15.55},
    "Tambacounda": {"lat": 13.77, "lon": -13.77},
    "Kedougou": {"lat": 12.55, "lon": -12.18},
    "Matam": {"lat": 15.65, "lon": -13.25},
}

COLOR_SCALES = {
    "population": "YlOrRd",
    "demographie": "PuBuGn",
    "education": "Blues",
    "sante": "Greens",
    "economie": "Oranges",
}


def _get_colorscale(dataset_key: str | None) -> str:
    if dataset_key and dataset_key in COLOR_SCALES:
        return COLOR_SCALES[dataset_key]
    return "Blues"


def create_choropleth(
    df: pd.DataFrame,
    indicator: str,
    year: int,
    title: str = "",
    dataset_key: str | None = None,
) -> go.Figure:
    data = df[df["Annee"] == year][["Region", indicator]].copy()

    colorscale = _get_colorscale(dataset_key)

    fig = px.choropleth(
        data,
        geojson=SENEGAL_REGIONS_GEOJSON,
        locations="Region",
        featureidkey="properties.Region",
        color=indicator,
        color_continuous_scale=colorscale,
        title=title or f"{indicator} par region ({year})",
    )
    fig.update_geos(
        fitbounds="locations",
        visible=False,
        showcountries=True,
        countrycolor="rgba(0,0,0,0.3)",
        showlakes=False,
        bgcolor="rgba(0,0,0,0)",
    )
    fig.update_layout(
        height=650,
        template="plotly_white",
        margin=dict(l=0, r=0, t=60, b=0),
        coloraxis_colorbar=dict(
            title=dict(text=indicator, font=dict(size=13)),
            thickness=15,
            len=0.6,
        ),
    )
    fig.update_traces(
        marker_line_color="white",
        marker_line_width=1.5,
        hovertemplate="<b>%{location}</b><br>" + indicator + ": %{z:,.1f}<extra></extra>",
    )
    return fig


def create_map_with_markers(
    df: pd.DataFrame,
    indicator: str,
    year: int,
    dataset_key: str | None = None,
) -> go.Figure:
    data = df[df["Annee"] == year].copy()
    data["lat"] = data["Region"].map(lambda r: REGION_CENTERS.get(r, {}).get("lat", 0))
    data["lon"] = data["Region"].map(lambda r: REGION_CENTERS.get(r, {}).get("lon", 0))

    colorscale = _get_colorscale(dataset_key)

    fig = go.Figure()

    fig.add_trace(go.Scattergeo(
        lon=data["lon"],
        lat=data["lat"],
        text=data.apply(
            lambda row: f"<b>{row['Region']}</b><br>{indicator}: {row[indicator]:,.1f}",
            axis=1,
        ),
        hoverinfo="text",
        marker=dict(
            size=data[indicator] / data[indicator].max() * 50 + 10,
            color=data[indicator],
            colorscale=colorscale,
            colorbar=dict(title=indicator),
            line=dict(width=1, color="white"),
            sizemode="diameter",
        ),
    ))

    fig.update_geos(
        center={"lat": 14.5, "lon": -14.5},
        projection_scale=5.5,
        showcountries=True,
        countrycolor="rgba(0,0,0,0.3)",
        showland=True,
        landcolor="rgb(243, 243, 243)",
        showlakes=False,
    )
    fig.update_layout(
        height=650,
        template="plotly_white",
        title=f"{indicator} par region ({year})",
        margin=dict(l=0, r=0, t=60, b=0),
    )
    return fig
