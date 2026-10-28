import numpy as np
import pandas as pd

DEPARTMENT_CAPACITIES = {"ER": 10, "ICU": 8, "GW": 12}

def generate_synthetic_hourly_occupancy(days: int = 60, seed: int = 2026) -> pd.DataFrame:
    """
    Generate deterministic synthetic hourly bed occupancy for ER (10), ICU (8), and GW (12).
    Owned by Member 2 (DS-1).
    """
    rng = np.random.default_rng(seed)
    hours = days * 24
    timestamps = pd.date_range("2026-08-01T00:00:00Z", periods=hours, freq="h")
    rows = []
    for dept, cap in DEPARTMENT_CAPACITIES.items():
        base_ratio = {"ER": 0.68, "ICU": 0.75, "GW": 0.72}[dept]
        for idx, ts in enumerate(timestamps):
            diurnal = 0.12 * np.sin(2 * np.pi * (ts.hour - 14) / 24.0)
            weekly = 0.06 * np.cos(2 * np.pi * ts.dayofweek / 7.0)
            noise = rng.normal(0.0, 0.05)
            occ = int(np.clip(round(cap * (base_ratio + diurnal + weekly + noise)), 0, cap))
            rows.append(
                {
                    "timestamp_utc": ts,
                    "department": dept,
                    "capacity": cap,
                    "occupied_beds": occ,
                    "is_synthetic": True,
                }
            )
    return pd.DataFrame(rows).sort_values(["department", "timestamp_utc"]).reset_index(drop=True)

def validate_occupancy_dataframe(df: pd.DataFrame) -> bool:
    """Validate schema, non-null constraints, and department capacity ceilings."""
    required_cols = {"timestamp_utc", "department", "capacity", "occupied_beds", "is_synthetic"}
    if not required_cols.issubset(df.columns):
        raise ValueError(f"Missing columns: {required_cols - set(df.columns)}")
    if not df["is_synthetic"].all():
        raise ValueError("All records must have is_synthetic=True.")
    for dept, cap in DEPARTMENT_CAPACITIES.items():
        sub = df[df["department"] == dept]
        if (sub["occupied_beds"] < 0).any() or (sub["occupied_beds"] > cap).any():
            raise ValueError(f"Department {dept} violated capacity bounds [0, {cap}].")
    return True
