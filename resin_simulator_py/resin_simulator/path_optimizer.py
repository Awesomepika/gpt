"""Simple path-style recommendation for overflow avoidance."""

from __future__ import annotations

from .material_db import Material
from .process_model import FoamProcessInput, TrayGeometry, simulate_foam_fill


PATH_STYLES = ["zigzag", "outer loop", "center focus"]


def recommend_path(material: Material, geometry: TrayGeometry, process: FoamProcessInput) -> tuple[str, dict[str, float]]:
    scores: dict[str, float] = {}
    for style in PATH_STYLES:
        candidate = FoamProcessInput(
            flow_cc_s=process.flow_cc_s,
            robot_speed_mm_s=process.robot_speed_mm_s,
            dispense_time_s=process.dispense_time_s,
            path_style=style,
            grid_nx=process.grid_nx,
            grid_ny=process.grid_ny,
        )
        result = simulate_foam_fill(material, geometry, candidate)
        overflow_penalty = 1000 if result.overflow else 0
        fill_penalty = abs(92 - result.fill_ratio_pct) * 2
        peak_penalty = max(0, result.max_height_mm - geometry.wall_height_mm * 0.9) * 5
        scores[style] = overflow_penalty + fill_penalty + peak_penalty
    best = min(scores, key=scores.get)
    return best, scores
