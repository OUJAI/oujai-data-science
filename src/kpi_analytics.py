import pandas as pd

def compute_bed_occupancy_rate_pct(occupied_bed_hours: float, capacity: int, total_hours: int) -> float:
    """Compute official Bed Occupancy Rate (BOR %) — Owned by Member 4 (DS-3)."""
    if capacity <= 0 or total_hours <= 0:
        raise ValueError("Capacity and total_hours must be positive.")
    return round((occupied_bed_hours / float(capacity * total_hours)) * 100.0, 2)

def compute_alos_hours(episodes_df: pd.DataFrame) -> float:
    """Compute Average Length of Stay (ALOS in hours) for completed synthetic episodes."""
    completed = episodes_df.dropna(subset=["admitted_at", "discharged_at"]).copy()
    if completed.empty:
        return 0.0
    durations = (
        pd.to_datetime(completed["discharged_at"]) - pd.to_datetime(completed["admitted_at"])
    ).dt.total_seconds() / 3600.0
    return round(float(durations.mean()), 2)

def compute_btt_minutes(turnaround_minutes: list[float]) -> float:
    """Compute mean Bed Turnaround Time (CLEANING -> AVAILABLE) in minutes."""
    if not turnaround_minutes:
        return 0.0
    return round(float(sum(turnaround_minutes) / len(turnaround_minutes)), 2)
