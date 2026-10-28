# OUJAI — Data Science, KPI Analytics & 24–72h Bed-Demand Forecasting (`oujai-data-science`)

## 1. Project Name and Summary
**`oujai-data-science`** houses the synthetic hospital data generator, automated data-quality validation checks, operational KPI calculation engine (Feature 6), and the 24–72 hour AI bed-demand forecasting pipeline (Feature 7) for **OUJAI — Hospital Digital Twin**.

## 2. Purpose and Responsibilities
- **Data Engineering (Member 2 — DS-1):** Generate deterministic, 100% synthetic historical occupancy series and patient episodes (`ER`: 10 beds, `ICU`: 8 beds, `GW`: 12 beds) and validate schema/domain constraints.
- **AI & Forecasting (Member 3 — DS-2):** Train and evaluate one primary forecasting model (`Ridge` / `HistGradientBoosting` lag-feature regressor or `Prophet`) against a mandatory **168-hour (7-day) Seasonal-Naive Baseline** using strict chronological train/validation/test splits (`70% / 15% / 15%`) with zero future leakage. Report **MAE**, **RMSE**, and **Masked MAPE**.
- **Operational Analytics (Member 4 — DS-3):** Implement verified formulas for Bed Occupancy Rate (BOR), Average Length of Stay (ALOS), Bed Turnaround Time (BTT), and inter-department transfer bottlenecks.

> **Mandatory Academic Disclaimer:** All datasets in this repository are synthetically simulated (`SEED=2026`). Evaluation metrics (MAE, RMSE, Masked MAPE) verify pipeline correctness on synthetic patterns and **must never be presented as proof of predictive accuracy in real clinical hospitals**.

## 3. Scope and Explicit Exclusions
- **In Scope:** Synthetic episode & hourly occupancy generation, data validation suite, KPI formulas, chronological time-series splitters, seasonal-naive baseline, ML forecaster, `joblib` serialization, and `pytest` verification suite.
- **Explicit Exclusions:** Real patient data (HIPAA/GDPR/clinical records strictly prohibited), deep-learning black boxes without baseline comparison, or random `train_test_split(shuffle=True)` on time-series data.

## 4. Primary Owner and Supporting Contributors
- **Primary Owner:** Member 3 — DS-2: AI and Forecasting (`<GITHUB_USERNAME_DS2>`)
- **Supporting Contributors:**
  - Member 2 — DS-1 (`<GITHUB_USERNAME_DS1>`): Synthetic episode generator & data-quality validation checks (`src/synthetic_generator.py`)
  - Member 4 — DS-3 (`<GITHUB_USERNAME_DS3>`): KPI formulas, bottleneck analytics & chart-ready aggregations (`src/kpi_analytics.py`)

## 5. Technology Stack and Prerequisites
- Python 3.11+
- `numpy`, `pandas`, `scikit-learn`, `joblib` (Optional: `prophet`)
- `pytest`
- Jupyter Notebook (`notebooks/`)

## 6. Installation and Setup Instructions
```bash
git clone https://github.com/oujai/oujai-data-science.git
cd oujai-data-science
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 7. Required Environment Variables
Optional: `OUJAI_RANDOM_SEED=2026` (defaults to `2026` in code for deterministic reproducibility).

## 8. Exact Commands to Run the Repository Locally
```bash
# Run the end-to-end synthetic data generation, KPI calculation, and 24-72h forecast evaluation pipeline
python3 -m src.run_pipeline
```

## 9. Expected Successful Startup Result
- Generates synthetic hourly occupancy for `ER` (cap 10), `ICU` (cap 8), and `GW` (cap 12).
- Performs chronological split (`Train -> Val -> Test` with zero timestamp overlap).
- Prints comparative metrics (`MAE`, `RMSE`, `Masked MAPE`) for the **Primary Forecaster** vs. **Seasonal-Naive (168h) Baseline** across 24–72h horizons and writes `reports/latest_evaluation_summary.json`.

## 10. Testing Commands and Expected Results
```bash
pytest -v
```
Expected result: All tests in `tests/test_ds_pipeline.py` pass (`PASSED`), verifying capacity bounds (`0 <= ER <= 10`, `0 <= ICU <= 8`, `0 <= GW <= 12`), chronological leakage prevention, KPI math accuracy, and forecast output schema compliance.

## 11. Folder Structure
```text
oujai-data-science/
├── .gitignore                          # Ignore large raw artifacts & venv
├── README.md                           # Repository documentation
├── requirements.txt                    # Python data science dependencies
├── data/
│   └── README.md                       # Synthetic dataset schema & seed instructions
├── models/
│   └── README.md                       # Serialized joblib model conventions
├── notebooks/
│   └── 01_eda_and_forecast_baseline.ipynb # Exploratory & baseline comparison notebook
├── reports/
│   └── README.md                       # Evaluation metrics & disclaimer notes
├── src/
│   ├── __init__.py
│   ├── synthetic_generator.py          # Deterministic synthetic data & quality validator (DS-1)
│   ├── kpi_analytics.py                # BOR, ALOS, BTT & bottleneck formulas (DS-3)
│   ├── forecasting.py                  # Chronological split, Seasonal-Naive & ML model (DS-2)
│   └── run_pipeline.py                 # CLI runner producing verified metrics & JSON output
└── tests/
    └── test_ds_pipeline.py             # Unit tests for leakage prevention, KPIs & schemas
```

## 12. Schemas and Interfaces Owned by This Repository
- `ForecastBatchPayload` JSON contract consumed by `oujai-backend`, `oujai-web`, and `oujai-mobile`.
- Departmental KPI summary dictionary (`bor_pct`, `alos_hours`, `btt_minutes`, `transfer_wait_minutes`).

## 13. Dependencies on Other OUJAI Repositories
- [`oujai-docs`](https://github.com/oujai/oujai-docs): Implements the mathematical formulas and forecast JSON schema in `contracts/`.
- [`oujai-backend`](https://github.com/oujai/oujai-backend): Consumes exported `.joblib` model artifacts and forecast JSON batches.

## 14. How to Contribute
Create a branch `ds/<id>-<slug>`, run `pytest -v` and `python3 -m src.run_pipeline`, and submit a PR reviewed by Member 3 (DS-2).

## 15. Troubleshooting
- **MAPE explodes or returns `inf`:** Always use `masked_mape()` in `src/forecasting.py`, which filters out any `y_true == 0` timestamps before computing percentage errors.

## 16. Security and Synthetic-Data Requirements
Every generated record must include `"is_synthetic": true` and synthetic IDs (`EPI-SYN-*`, `PAT-SYN-*`).

## 17. Definition of Done
- [x] Deterministic synthetic data generator obeys 30-bed department caps (`ER=10`, `ICU=8`, `GW=12`).
- [x] Chronological train/val/test split strictly verified by unit test (`max(train.ts) < min(val.ts) < min(test.ts)`).
- [x] Seasonal-Naive baseline and ML model evaluated on MAE, RMSE, and Masked MAPE for 24–72h horizons.

## 18. Related Repositories
- Central Contracts: [`oujai-docs`](https://github.com/oujai/oujai-docs)
- Backend API: [`oujai-backend`](https://github.com/oujai/oujai-backend)
- IoT Simulator: [`oujai-iot-simulator`](https://github.com/oujai/oujai-iot-simulator)
