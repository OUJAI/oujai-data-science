import json
from pathlib import Path
from src.synthetic_generator import generate_synthetic_hourly_occupancy, validate_occupancy_dataframe
from src.forecasting import evaluate_department_forecast

def main():
    df = generate_synthetic_hourly_occupancy(days=60, seed=2026)
    validate_occupancy_dataframe(df)
    results = {
        "is_synthetic_evaluation": True,
        "disclaimer": (
            "Synthetic-data evaluation only. Metrics verify pipeline integrity and must not "
            "be presented as proof of clinical accuracy in real hospitals."
        ),
        "departments": {},
    }
    for dept in ["ER", "ICU", "GW"]:
        dept_df = df[df["department"] == dept]
        results["departments"][dept] = evaluate_department_forecast(dept_df)
    out_path = Path(__file__).resolve().parent.parent / "reports" / "latest_evaluation_summary.json"
    out_path.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(results, indent=2))

if __name__ == "__main__":
    main()
