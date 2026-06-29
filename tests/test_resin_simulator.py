from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "resin_simulator_py"))

from resin_simulator.material_db import MaterialDB
from resin_simulator.process_model import FoamProcessInput, TrayGeometry, simulate_foam_fill, tray_void_volume_l
from resin_simulator.resin_models import EVRProcessInput, calculate_evr_process


def test_seed_materials_and_export_import(tmp_path):
    db = MaterialDB(tmp_path / "materials.sqlite3")
    db.seed_defaults()
    assert len(db.list()) >= 2
    payload = db.export_json()
    other = MaterialDB(tmp_path / "other.sqlite3")
    assert other.import_json(payload) >= 2


def test_evr_calculation_returns_risk_and_pressure(tmp_path):
    db = MaterialDB(tmp_path / "materials.sqlite3")
    db.seed_defaults()
    material = db.list()[0]
    result = calculate_evr_process(material, EVRProcessInput(18, 18, 2, 90, material.purge_interval_min))
    assert result.total_pressure_bar > 0
    assert result.pressure_risk in {"OK", "WATCH", "NG"}
    assert 0 <= result.mixing_quality_pct <= 100


def test_foam_fill_volume_and_heightmap(tmp_path):
    db = MaterialDB(tmp_path / "materials.sqlite3")
    db.seed_defaults()
    material = db.list()[0]
    geometry = TrayGeometry()
    result = simulate_foam_fill(material, geometry, FoamProcessInput(flow_cc_s=18, dispense_time_s=30))
    assert tray_void_volume_l(geometry) > 0
    assert len(result.heightmap_mm) == 64
    assert len(result.heightmap_mm[0]) == 96
    assert result.fill_ratio_pct > 0
