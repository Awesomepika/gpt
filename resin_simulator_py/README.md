# Resin / Graco EVR Digital Twin Simulator

Python + Streamlit simulator for resin process validation. It combines:

- Graco EVR-style 3D digital twin HTML embed
- SQLite material database with seed foam and thermal resin examples
- EVR/fluid-machine pressure, residence, purge, mixing and capacity calculations
- Foam filling, heightmap and overflow risk simulation
- Minimal operator inputs: material, flow, slot width/gap, robot speed and purge interval

## Run

```bash
cd resin_simulator_py
python -m venv .venv
. .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
streamlit run app.py
```

## CLI smoke demo

```bash
cd resin_simulator_py
python cli_demo.py
```

## Notes

Do not run the app directly inside a ZIP archive. Extract the folder first so SQLite and Streamlit can write runtime files.
