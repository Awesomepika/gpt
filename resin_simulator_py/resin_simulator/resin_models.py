"""Fluid-machine calculations for Graco EVR-style dispense processes."""

from __future__ import annotations

from dataclasses import dataclass
from math import pi

from .material_db import Material


@dataclass(slots=True)
class EVRProcessInput:
    flow_cc_s: float
    slot_width_mm: float
    slot_gap_mm: float
    robot_speed_mm_s: float
    purge_interval_min: float
    pipe_length_m: float = 3.0
    pipe_inner_diameter_mm: float = 9.5
    static_mixer_volume_cc: float = 18.0
    nozzle_land_length_mm: float = 25.0
    pump_pressure_limit_bar: float = 210.0
    evr_max_flow_cc_s: float = 80.0
    discharge_coefficient: float = 0.72
    ratio_error_pct: float = 1.0


@dataclass(slots=True)
class EVRProcessResult:
    pipe_pressure_bar: float
    nozzle_pressure_bar: float
    total_pressure_bar: float
    pressure_usage_pct: float
    pressure_risk: str
    nozzle_residence_s: float
    mixer_residence_s: float
    purge_risk: str
    ratio_error_pct: float
    mixing_quality_pct: float
    capacity_usage_pct: float
    bead_area_mm2: float
    bead_height_mm: float
    dispenseability: str


def calculate_evr_process(material: Material, process: EVRProcessInput) -> EVRProcessResult:
    q_m3_s = process.flow_cc_s * 1e-6
    mu = max(material.viscosity_pa_s, 0.001)
    pipe_d_m = process.pipe_inner_diameter_mm / 1000
    pipe_radius_m = pipe_d_m / 2
    pipe_pressure_pa = 8 * mu * process.pipe_length_m * q_m3_s / (pi * pipe_radius_m**4)

    slot_w_m = process.slot_width_mm / 1000
    slot_gap_m = process.slot_gap_mm / 1000
    land_m = process.nozzle_land_length_mm / 1000
    nozzle_pressure_pa = 12 * mu * land_m * q_m3_s / max(slot_w_m * slot_gap_m**3, 1e-15)
    nozzle_pressure_pa /= max(process.discharge_coefficient, 0.1)

    total_bar = (pipe_pressure_pa + nozzle_pressure_pa) / 100_000
    pressure_usage = total_bar / process.pump_pressure_limit_bar * 100
    pressure_risk = "OK" if pressure_usage < 70 else "WATCH" if pressure_usage < 95 else "NG"

    slot_area_mm2 = max(process.slot_width_mm * process.slot_gap_mm, 0.001)
    nozzle_volume_cc = slot_area_mm2 * process.nozzle_land_length_mm / 1000
    nozzle_residence_s = nozzle_volume_cc / max(process.flow_cc_s, 0.001)
    mixer_residence_s = process.static_mixer_volume_cc / max(process.flow_cc_s, 0.001)

    purge_ratio = process.purge_interval_min / max(material.pot_life_min, 0.1)
    purge_risk = "OK" if purge_ratio < 0.35 else "WATCH" if purge_ratio < 0.75 else "NG"

    capacity_usage = process.flow_cc_s / max(process.evr_max_flow_cc_s, 0.001) * 100
    mix_penalty = min(35, material.viscosity_pa_s / 40) + min(20, process.ratio_error_pct * 4)
    residence_bonus = min(15, mixer_residence_s * 2)
    mixing_quality = max(0, min(100, 92 - mix_penalty + residence_bonus))

    bead_area_mm2 = process.flow_cc_s * 1000 / max(process.robot_speed_mm_s, 0.001)
    bead_height_mm = bead_area_mm2 / max(process.slot_width_mm, 0.001)
    if pressure_risk == "NG" or capacity_usage > 100:
        dispenseability = "NG"
    elif pressure_risk == "WATCH" or capacity_usage > 85 or mixing_quality < 70:
        dispenseability = "WATCH"
    else:
        dispenseability = "OK"

    return EVRProcessResult(
        pipe_pressure_bar=pipe_pressure_pa / 100_000,
        nozzle_pressure_bar=nozzle_pressure_pa / 100_000,
        total_pressure_bar=total_bar,
        pressure_usage_pct=pressure_usage,
        pressure_risk=pressure_risk,
        nozzle_residence_s=nozzle_residence_s,
        mixer_residence_s=mixer_residence_s,
        purge_risk=purge_risk,
        ratio_error_pct=process.ratio_error_pct,
        mixing_quality_pct=mixing_quality,
        capacity_usage_pct=capacity_usage,
        bead_area_mm2=bead_area_mm2,
        bead_height_mm=bead_height_mm,
        dispenseability=dispenseability,
    )
