"""Foaming resin tray filling and overflow model."""

from __future__ import annotations

from dataclasses import dataclass
from math import pi
from .material_db import Material


@dataclass(slots=True)
class TrayGeometry:
    length_mm: float = 360.0
    width_mm: float = 220.0
    wall_height_mm: float = 34.0
    cell_diameter_mm: float = 46.0
    cell_pitch_mm: float = 50.0
    cell_height_mm: float = 30.0
    rows: int = 4
    cols: int = 6


@dataclass(slots=True)
class FoamProcessInput:
    flow_cc_s: float = 18.0
    robot_speed_mm_s: float = 90.0
    dispense_time_s: float = 30.0
    path_style: str = "zigzag"
    grid_nx: int = 96
    grid_ny: int = 64


@dataclass(slots=True)
class FoamFillResult:
    tray_void_l: float
    raw_volume_l: float
    expanded_volume_l: float
    fill_ratio_pct: float
    max_height_mm: float
    overflow: bool
    low_fill: bool
    spreading_coefficient: float
    heightmap_mm: list[list[float]]


def tray_void_volume_l(geometry: TrayGeometry) -> float:
    tray_volume_mm3 = geometry.length_mm * geometry.width_mm * geometry.wall_height_mm
    cell_volume_mm3 = pi * (geometry.cell_diameter_mm / 2) ** 2 * min(
        geometry.cell_height_mm, geometry.wall_height_mm
    )
    occupied_mm3 = geometry.rows * geometry.cols * cell_volume_mm3
    return max(tray_volume_mm3 - occupied_mm3, 0) / 1_000_000


def _path_points(style: str, nx: int, ny: int) -> list[tuple[int, int]]:
    points: list[tuple[int, int]] = []
    if style == "outer loop":
        margin = max(4, min(nx, ny) // 8)
        for x in range(margin, nx - margin):
            points.append((x, margin))
        for y in range(margin, ny - margin):
            points.append((nx - margin - 1, y))
        for x in range(nx - margin - 1, margin, -1):
            points.append((x, ny - margin - 1))
        for y in range(ny - margin - 1, margin, -1):
            points.append((margin, y))
    elif style == "center focus":
        cx, cy = nx // 2, ny // 2
        for r in range(1, min(nx, ny) // 3):
            points.extend([(cx + r, cy), (cx, cy + r), (cx - r, cy), (cx, cy - r)])
    else:
        lanes = 8
        for lane in range(lanes):
            y = int((lane + 0.5) * ny / lanes)
            xs = range(8, nx - 8) if lane % 2 == 0 else range(nx - 9, 7, -1)
            points.extend((x, y) for x in xs)
    return points or [(nx // 2, ny // 2)]


def simulate_foam_fill(material: Material, geometry: TrayGeometry, process: FoamProcessInput) -> FoamFillResult:
    void_l = tray_void_volume_l(geometry)
    raw_l = process.flow_cc_s * process.dispense_time_s / 1000
    expanded_l = raw_l * max(material.expansion_ratio, 1.0)
    fill_ratio = expanded_l / max(void_l, 1e-9) * 100
    avg_height = fill_ratio / 100 * geometry.wall_height_mm

    nx, ny = process.grid_nx, process.grid_ny
    heightmap = [[0.0 for _ in range(nx)] for _ in range(ny)]
    points = _path_points(process.path_style, nx, ny)
    sampled_points = points[:: max(1, len(points) // 900)]
    dose_per_point = expanded_l * 1_000_000 / max(len(sampled_points), 1)  # mm3
    cell_area = geometry.length_mm * geometry.width_mm / (nx * ny)
    sigma = max(1.2, min(10.0, 500 / max(material.viscosity_pa_s, 1.0)))
    radius = max(2, int(sigma * 3))

    for px, py in sampled_points:
        weights: list[tuple[int, int, float]] = []
        total_weight = 0.0
        for y in range(max(0, py - radius), min(ny, py + radius + 1)):
            for x in range(max(0, px - radius), min(nx, px + radius + 1)):
                weight = pow(2.718281828, -((x - px) ** 2 + (y - py) ** 2) / (2 * sigma**2))
                weights.append((x, y, weight))
                total_weight += weight
        for x, y, weight in weights:
            heightmap[y][x] += (weight / total_weight) * dose_per_point / cell_area

    mean_height = sum(sum(row) for row in heightmap) / (nx * ny)
    if mean_height > 0:
        scale = avg_height / mean_height
        heightmap = [[value * scale for value in row] for row in heightmap]
    max_height = max(max(row) for row in heightmap)
    overflow = max_height > geometry.wall_height_mm or fill_ratio > 100
    low_fill = fill_ratio < 85

    return FoamFillResult(
        tray_void_l=void_l,
        raw_volume_l=raw_l,
        expanded_volume_l=expanded_l,
        fill_ratio_pct=fill_ratio,
        max_height_mm=max_height,
        overflow=overflow,
        low_fill=low_fill,
        spreading_coefficient=sigma,
        heightmap_mm=heightmap,
    )
