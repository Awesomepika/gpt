"""Resin process simulator package."""

from .material_db import Material, MaterialDB
from .resin_models import calculate_evr_process
from .process_model import TrayGeometry, FoamProcessInput, simulate_foam_fill

__all__ = [
    "Material",
    "MaterialDB",
    "calculate_evr_process",
    "TrayGeometry",
    "FoamProcessInput",
    "simulate_foam_fill",
]
