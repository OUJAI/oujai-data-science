import pandas as pd
from src.synthetic_generator import generate_synthetic_hourly_occupancy, validate_occupancy_dataframe
from src.kpi_analytics import compute_bed_occupancy_rate_pct, compute_alos_hours, compute_btt_minutes
from src.forecasting import chronological_split, evaluate_department_forecast

def test_synthetic_occupancy_respects_30_bed_caps():
    df = generate_synthetic_hourly_occupancy(days=14, seed=2026)
    assert validate_occupancy_dataframe(df) is True
    assert set(df["department"].unique()) == {"ER", "ICU", "GW"}

def test_chronological_split_has_zero_leakage():
    df = generate_synthetic_hourly_occupancy(days=20, seed=2026)
    icu_df = df[df["department"] == "ICU"]
    train, val, test = chronological_split(icu_df)
    assert train["timestamp_utc"].max() < val["timestamp_utc"].min()
    assert val["timestamp_utc"].max() < test["timestamp_utc"].min()

def test_kpi_formulas():
    assert compute_bed_occupancy_rate_pct(occupied_bed_hours=180, capacity=10, total_hours=24) == 75.0
    episodes = pd.DataFrame(
        [
            {"admitted_at": "2026-10-01T00:00:00Z", "discharged_at": "2026-10-02T00:00:00Z"},
            {"admitted_at": "2026-10-01T00:00:00Z", "discharged_at": "2026-10-01T12:00:00Z"},
        ]
    )
    assert compute_alos_hours(episodes) == 18.0
    assert compute_btt_minutes([20.0, 40.0, 30.0]) == 30.0

def test_forecast_evaluation_runs_and_compares_baseline():
    df = generate_synthetic_hourly_occupancy(days=30, seed=2026)
    er_eval = evaluate_department_forecast(df[df["department"] == "ER"])
    assert "primary" in er_eval["metrics"]
    assert "baseline" in er_eval["metrics"]
    assert er_eval["metrics"]["primary"]["mae"] >= 0.0
