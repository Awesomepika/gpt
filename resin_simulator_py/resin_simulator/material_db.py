"""SQLite-backed material database for resin process simulations."""

from __future__ import annotations

from dataclasses import asdict, dataclass
import json
import sqlite3
from pathlib import Path
from typing import Iterable


@dataclass(slots=True)
class Material:
    name: str
    resin_type: str
    chemistry: str
    ratio_ab: str
    viscosity_pa_s: float
    density_g_cc: float
    pot_life_min: float
    cure_time_min: float
    thermal_conductivity_w_mk: float
    expansion_ratio: float
    rise_time_min: float
    gel_time_min: float
    hardness: str
    thixotropic_index: float
    filler_wt_pct: float
    specific_heat_j_gk: float
    dielectric_strength_kv_mm: float
    purge_interval_min: float
    source: str
    notes: str


SEED_MATERIALS = [
    Material(
        name="Foam Silicone 200PaS 2.5x",
        resin_type="Foam",
        chemistry="Two-part silicone foam",
        ratio_ab="1:1",
        viscosity_pa_s=200.0,
        density_g_cc=1.05,
        pot_life_min=22.0,
        cure_time_min=60.0,
        thermal_conductivity_w_mk=0.22,
        expansion_ratio=2.5,
        rise_time_min=5.0,
        gel_time_min=18.0,
        hardness="Shore 00 45",
        thixotropic_index=1.2,
        filler_wt_pct=0.0,
        specific_heat_j_gk=1.45,
        dielectric_strength_kv_mm=18.0,
        purge_interval_min=5.0,
        source="User seed example",
        notes="Baseline foaming resin: 200 Pa·s, 22 min pot life, 5 min rise, 2.5x expansion.",
    ),
    Material(
        name="Thermal Gap Filler Public TDS Example",
        resin_type="Thermal",
        chemistry="Filled silicone gap filler",
        ratio_ab="1:1",
        viscosity_pa_s=450.0,
        density_g_cc=2.7,
        pot_life_min=35.0,
        cure_time_min=120.0,
        thermal_conductivity_w_mk=3.0,
        expansion_ratio=1.0,
        rise_time_min=0.0,
        gel_time_min=40.0,
        hardness="Shore 00 65",
        thixotropic_index=3.2,
        filler_wt_pct=82.0,
        specific_heat_j_gk=1.0,
        dielectric_strength_kv_mm=12.0,
        purge_interval_min=10.0,
        source="Public TDS-style placeholder",
        notes="Replace with internal TDS where available.",
    ),
]


class MaterialDB:
    def __init__(self, path: str | Path = "materials.sqlite3") -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self) -> None:
        fields = ",\n".join(
            [
                "name TEXT PRIMARY KEY",
                "resin_type TEXT NOT NULL",
                "chemistry TEXT NOT NULL",
                "ratio_ab TEXT NOT NULL",
                "viscosity_pa_s REAL NOT NULL",
                "density_g_cc REAL NOT NULL",
                "pot_life_min REAL NOT NULL",
                "cure_time_min REAL NOT NULL",
                "thermal_conductivity_w_mk REAL NOT NULL",
                "expansion_ratio REAL NOT NULL",
                "rise_time_min REAL NOT NULL",
                "gel_time_min REAL NOT NULL",
                "hardness TEXT NOT NULL",
                "thixotropic_index REAL NOT NULL",
                "filler_wt_pct REAL NOT NULL",
                "specific_heat_j_gk REAL NOT NULL",
                "dielectric_strength_kv_mm REAL NOT NULL",
                "purge_interval_min REAL NOT NULL",
                "source TEXT NOT NULL",
                "notes TEXT NOT NULL",
            ]
        )
        with self._connect() as conn:
            conn.execute(f"CREATE TABLE IF NOT EXISTS materials ({fields})")

    def seed_defaults(self) -> None:
        for material in SEED_MATERIALS:
            self.upsert(material)

    def upsert(self, material: Material) -> None:
        data = asdict(material)
        columns = list(data)
        placeholders = ", ".join([":" + c for c in columns])
        update = ", ".join([f"{c}=excluded.{c}" for c in columns if c != "name"])
        with self._connect() as conn:
            conn.execute(
                f"INSERT INTO materials ({', '.join(columns)}) VALUES ({placeholders}) "
                f"ON CONFLICT(name) DO UPDATE SET {update}",
                data,
            )

    def list(self) -> list[Material]:
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM materials ORDER BY resin_type, name").fetchall()
        return [Material(**dict(row)) for row in rows]

    def get(self, name: str) -> Material:
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM materials WHERE name=?", (name,)).fetchone()
        if row is None:
            raise KeyError(f"Unknown material: {name}")
        return Material(**dict(row))

    def delete(self, name: str) -> None:
        with self._connect() as conn:
            conn.execute("DELETE FROM materials WHERE name=?", (name,))

    def export_json(self) -> str:
        return json.dumps([asdict(m) for m in self.list()], ensure_ascii=False, indent=2)

    def import_json(self, payload: str) -> int:
        records = json.loads(payload)
        count = 0
        for record in records:
            self.upsert(Material(**record))
            count += 1
        return count
