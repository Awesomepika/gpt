from __future__ import annotations

import tempfile

from resin_simulator.material_db import MaterialDB
from resin_simulator.process_model import FoamProcessInput, TrayGeometry, simulate_foam_fill
from resin_simulator.resin_models import EVRProcessInput, calculate_evr_process


def main() -> None:
    db = MaterialDB(tempfile.gettempdir() + "/resin_simulator_demo.sqlite3")
    db.seed_defaults()
    material = db.list()[0]
    evr = calculate_evr_process(material, EVRProcessInput(18, 18, 2, 90, material.purge_interval_min))
    foam = simulate_foam_fill(material, TrayGeometry(), FoamProcessInput(flow_cc_s=18, robot_speed_mm_s=90))
    print(f"Material: {material.name}")
    print(f"Total pressure: {evr.total_pressure_bar:.1f} bar ({evr.pressure_risk})")
    print(f"Mixer residence: {evr.mixer_residence_s:.1f} s, mixing: {evr.mixing_quality_pct:.0f}%")
    print(f"Foam fill: {foam.fill_ratio_pct:.1f}%, max height: {foam.max_height_mm:.1f} mm, overflow={foam.overflow}")


if __name__ == "__main__":
    main()
