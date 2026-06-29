from __future__ import annotations

from pathlib import Path
import tempfile

import pandas as pd
import streamlit as st

from resin_simulator.material_db import Material, MaterialDB
from resin_simulator.path_optimizer import recommend_path
from resin_simulator.process_model import FoamProcessInput, TrayGeometry, simulate_foam_fill
from resin_simulator.resin_models import EVRProcessInput, calculate_evr_process
from resin_simulator.visualization import heightmap_figure, metrics_gauge

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "materials.sqlite3"

st.set_page_config(page_title="Resin Digital Twin", layout="wide", initial_sidebar_state="collapsed")
st.markdown("""
<style>
.block-container{padding-top:1rem}.metric-card{border:1px solid #26374f;border-radius:14px;padding:14px;background:#111827;color:#eef}.risk-ok{color:#31c48d}.risk-watch{color:#faca15}.risk-ng{color:#f05252}
iframe{border-radius:18px;border:1px solid #26374f;box-shadow:0 24px 70px rgba(0,0,0,.28)}
</style>
""", unsafe_allow_html=True)

@st.cache_resource
def get_db() -> MaterialDB:
    db = MaterialDB(DB_PATH)
    db.seed_defaults()
    return db


def risk_text(label: str, value: str) -> None:
    klass = {"OK": "risk-ok", "WATCH": "risk-watch", "NG": "risk-ng"}.get(value, "")
    st.markdown(f"**{label}:** <span class='{klass}'>{value}</span>", unsafe_allow_html=True)


db = get_db()
materials = db.list()
material_names = [m.name for m in materials]

st.title("Resin / Graco EVR Digital Twin Simulator")
st.caption("실제 설비형 3D 디지털 트윈 + Material DB + 유체기계/발포 충전 계산 엔진")

tab_3d, tab_calc, tab_db = st.tabs(["3D Digital Twin", "Resin / Fluid Machine", "Material DB"])

with tab_3d:
    html = (ROOT / "assets" / "graco_evr_3d.html").read_text(encoding="utf-8")
    st.components.v1.html(html, height=730, scrolling=False)

with tab_calc:
    left, right = st.columns([0.34, 0.66], gap="large")
    with left:
        st.subheader("Core Inputs")
        selected = st.selectbox("Material", material_names)
        material = db.get(selected)
        flow = st.slider("Flow Q [cc/s]", 1.0, 80.0, 18.0, 0.5)
        slot_width = st.slider("Slot width [mm]", 1.0, 80.0, 18.0, 0.5)
        slot_gap = st.slider("Slot gap [mm]", 0.5, 10.0, 2.0, 0.1)
        robot_speed = st.slider("Robot speed [mm/s]", 5.0, 300.0, 90.0, 1.0)
        purge_interval = st.slider("Purge interval [min]", 1.0, 60.0, material.purge_interval_min, 0.5)
        with st.expander("Advanced constants"):
            pipe_length = st.number_input("Pipe length [m]", 0.1, 20.0, 3.0)
            pipe_id = st.number_input("Pipe ID [mm]", 2.0, 30.0, 9.5)
            mixer_volume = st.number_input("Static mixer volume [cc]", 1.0, 200.0, 18.0)
            nozzle_land = st.number_input("Nozzle land length [mm]", 1.0, 120.0, 25.0)
            pressure_limit = st.number_input("Pump pressure limit [bar]", 10.0, 350.0, 210.0)
            evr_capacity = st.number_input("EVR max flow [cc/s]", 5.0, 200.0, 80.0)

    evr = calculate_evr_process(
        material,
        EVRProcessInput(
            flow_cc_s=flow,
            slot_width_mm=slot_width,
            slot_gap_mm=slot_gap,
            robot_speed_mm_s=robot_speed,
            purge_interval_min=purge_interval,
            pipe_length_m=pipe_length,
            pipe_inner_diameter_mm=pipe_id,
            static_mixer_volume_cc=mixer_volume,
            nozzle_land_length_mm=nozzle_land,
            pump_pressure_limit_bar=pressure_limit,
            evr_max_flow_cc_s=evr_capacity,
        ),
    )
    geometry = TrayGeometry()
    foam_process = FoamProcessInput(flow_cc_s=flow, robot_speed_mm_s=robot_speed, dispense_time_s=30.0, path_style="zigzag")
    foam = simulate_foam_fill(material, geometry, foam_process)
    best_path, path_scores = recommend_path(material, geometry, foam_process)

    with right:
        st.subheader("EVR / Fluid Machine")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Total pressure", f"{evr.total_pressure_bar:.1f} bar")
        c2.metric("Mixer residence", f"{evr.mixer_residence_s:.1f} s")
        c3.metric("Mixing quality", f"{evr.mixing_quality_pct:.0f}%")
        c4.metric("EVR usage", f"{evr.capacity_usage_pct:.0f}%")
        r1, r2, r3 = st.columns(3)
        with r1: risk_text("Pressure", evr.pressure_risk)
        with r2: risk_text("Purge", evr.purge_risk)
        with r3: risk_text("Dispenseability", evr.dispenseability)
        g1, g2 = st.columns(2)
        with g1: st.plotly_chart(metrics_gauge("Pressure usage", evr.pressure_usage_pct, 120, "%"), use_container_width=True)
        with g2: st.plotly_chart(metrics_gauge("Fill ratio", foam.fill_ratio_pct, 120, "%"), use_container_width=True)

        st.subheader("Foam Fill / Overflow")
        f1, f2, f3, f4 = st.columns(4)
        f1.metric("Tray void", f"{foam.tray_void_l:.2f} L")
        f2.metric("Expanded resin", f"{foam.expanded_volume_l:.2f} L")
        f3.metric("Max height", f"{foam.max_height_mm:.1f} mm")
        f4.metric("Best path", best_path)
        if foam.overflow:
            st.error("Overflow risk: 최고 수위 또는 체적 충전율이 트레이 한계를 초과합니다.")
        elif foam.low_fill:
            st.warning("Low fill ratio: 목표 충전율보다 낮을 수 있습니다.")
        else:
            st.success("Foam fill window is acceptable.")
        st.plotly_chart(heightmap_figure(foam, geometry), use_container_width=True)
        st.caption(f"Path scores: {path_scores}")

with tab_db:
    st.subheader("Material DB")
    df = pd.DataFrame([m.__dict__ for m in db.list()])
    st.dataframe(df, use_container_width=True, hide_index=True)
    col_a, col_b = st.columns(2)
    with col_a:
        st.download_button("Export JSON", db.export_json(), "materials.json", "application/json")
        upload = st.file_uploader("Import JSON", type=["json"])
        if upload and st.button("Import materials"):
            count = db.import_json(upload.read().decode("utf-8"))
            st.success(f"Imported {count} materials. Refresh to view updates.")
    with col_b:
        st.write("Add / Update Material")
        with st.form("material_form"):
            name = st.text_input("Name", "New Resin")
            resin_type = st.selectbox("Resin type", ["Foam", "Thermal", "Potting", "Adhesive"])
            viscosity = st.number_input("Viscosity @25℃ [Pa·s]", 0.01, 5000.0, 200.0)
            density = st.number_input("Density [g/cc]", 0.1, 5.0, 1.05)
            pot_life = st.number_input("Pot life [min]", 0.1, 480.0, 22.0)
            expansion = st.number_input("Expansion ratio", 1.0, 20.0, 2.5)
            thermal_k = st.number_input("Thermal conductivity [W/mK]", 0.0, 20.0, 0.22)
            submitted = st.form_submit_button("Save material")
        if submitted:
            db.upsert(Material(name, resin_type, "TBD", "1:1", viscosity, density, pot_life, 60, thermal_k, expansion, 5, 18, "TBD", 1.0, 0, 1.2, 10, 5, "Manual", "Created in Streamlit UI"))
            st.success("Saved. Refresh to view updates.")
