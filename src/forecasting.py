import numpy as np
import pandas as pd

try:
    from sklearn.linear_model import Ridge as _SklearnRidge
    HAS_SKLEARN = True
except ImportError:
    HAS_SKLEARN = False


def chronological_split(
    dept_df: pd.DataFrame, train_frac: float = 0.70, val_frac: float = 0.15
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Strictly chronological dataset split preventing future data leakage.
    Owned by Member 3 (DS-2).
    """
    ordered = dept_df.sort_values("timestamp_utc").reset_index(drop=True)
    n = len(ordered)
    n_train = int(n * train_frac)
    n_val = int(n * (train_frac + val_frac))
    train = ordered.iloc[:n_train].copy()
    val = ordered.iloc[n_train:n_val].copy()
    test = ordered.iloc[n_val:].copy()
    assert train["timestamp_utc"].max() < val["timestamp_utc"].min()
    assert val["timestamp_utc"].max() < test["timestamp_utc"].min()
    return train, val, test


def compute_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> dict[str, float]:
    """Compute MAE, RMSE, and Masked MAPE (excluding zero-occupancy denominators)."""
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)
    mae = float(np.mean(np.abs(y_true - y_pred)))
    rmse = float(np.sqrt(np.mean((y_true - y_pred) ** 2)))
    non_zero_mask = y_true > 0
    if np.any(non_zero_mask):
        mape = float(
            np.mean(np.abs((y_true[non_zero_mask] - y_pred[non_zero_mask]) / y_true[non_zero_mask]))
            * 100.0
        )
    else:
        mape = 0.0
    return {"mae": round(mae, 3), "rmse": round(rmse, 3), "mape_pct": round(mape, 2)}


def _fit_predict_ridge(X_train: np.ndarray, y_train: np.ndarray, X_test: np.ndarray, alpha: float = 1.0) -> np.ndarray:
    """Fit L2-regularized linear regression via scikit-learn Ridge (or closed-form NumPy solver fallback)."""
    if HAS_SKLEARN:
        model = _SklearnRidge(alpha=alpha)
        model.fit(X_train, y_train)
        return model.predict(X_test)
    ones_tr = np.ones((X_train.shape[0], 1))
    ones_te = np.ones((X_test.shape[0], 1))
    Xd_tr = np.hstack([ones_tr, X_train])
    Xd_te = np.hstack([ones_te, X_test])
    reg = alpha * np.eye(Xd_tr.shape[1])
    reg[0, 0] = 0.0
    weights = np.linalg.solve(Xd_tr.T @ Xd_tr + reg, Xd_tr.T @ y_train)
    return Xd_te @ weights


def evaluate_department_forecast(dept_df: pd.DataFrame) -> dict:
    """
    Build lag + cyclical calendar features, compare Ridge regression model against
    a 168-hour (7-day) Seasonal-Naive baseline, and return metrics.
    """
    df = dept_df.sort_values("timestamp_utc").reset_index(drop=True).copy()
    df["lag_24h"] = df["occupied_beds"].shift(24)
    df["lag_48h"] = df["occupied_beds"].shift(48)
    df["lag_168h"] = df["occupied_beds"].shift(168)
    df["hour_sin"] = np.sin(2 * np.pi * df["timestamp_utc"].dt.hour / 24.0)
    df["hour_cos"] = np.cos(2 * np.pi * df["timestamp_utc"].dt.hour / 24.0)
    df = df.dropna().reset_index(drop=True)

    train, val, test = chronological_split(df)
    features = ["lag_24h", "lag_48h", "lag_168h", "hour_sin", "hour_cos"]

    raw_preds = _fit_predict_ridge(
        train[features].to_numpy(dtype=float),
        train["occupied_beds"].to_numpy(dtype=float),
        test[features].to_numpy(dtype=float),
        alpha=1.0,
    )
    cap = int(df["capacity"].iloc[0])
    primary_preds = np.clip(raw_preds, 0.0, float(cap))
    baseline_preds = test["lag_168h"].to_numpy(dtype=float)

    return {
        "department": str(df["department"].iloc[0]),
        "capacity": cap,
        "test_samples_hours": len(test),
        "primary_model": "Ridge_Lag24_48_168_Cyclical",
        "baseline_model": "SeasonalNaive_168h",
        "metrics": {
            "primary": compute_metrics(test["occupied_beds"].to_numpy(), primary_preds),
            "baseline": compute_metrics(test["occupied_beds"].to_numpy(), baseline_preds),
        },
    }
