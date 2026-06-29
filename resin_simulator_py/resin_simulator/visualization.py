"""Plotly visualization helpers."""

from __future__ import annotations

import plotly.graph_objects as go

from .process_model import FoamFillResult, TrayGeometry


def heightmap_figure(result: FoamFillResult, geometry: TrayGeometry) -> go.Figure:
    fig = go.Figure(
        data=[
            go.Surface(
                z=result.heightmap_mm,
                colorscale="Blues",
                opacity=0.9,
                showscale=True,
                colorbar={"title": "mm"},
            )
        ]
    )
    fig.update_layout(
        height=420,
        margin={"l": 0, "r": 0, "t": 30, "b": 0},
        title="Foam resin heightmap",
        scene={
            "zaxis": {"range": [0, geometry.wall_height_mm * 1.2], "title": "Height [mm]"},
            "xaxis": {"title": "Tray X"},
            "yaxis": {"title": "Tray Y"},
            "aspectmode": "manual",
            "aspectratio": {"x": 1.7, "y": 1, "z": 0.35},
        },
    )
    return fig


def metrics_gauge(title: str, value: float, limit: float, suffix: str = "") -> go.Figure:
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=value,
            title={"text": title},
            number={"suffix": suffix},
            gauge={
                "axis": {"range": [0, limit]},
                "bar": {"color": "#2f80ed"},
                "steps": [
                    {"range": [0, limit * 0.7], "color": "#e8f5e9"},
                    {"range": [limit * 0.7, limit * 0.95], "color": "#fff8e1"},
                    {"range": [limit * 0.95, limit], "color": "#ffebee"},
                ],
            },
        )
    )
    fig.update_layout(height=230, margin={"l": 20, "r": 20, "t": 40, "b": 20})
    return fig
