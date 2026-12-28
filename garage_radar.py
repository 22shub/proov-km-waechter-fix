# garage_radar.py
# Garage Radar: ranks the fleet by breakdown risk and forecasts when each car hits the 80% line.
# It reuses the real KM-Waechter rules (km_wachter.py) and the risk score (analyze.py).
#
# Run:  python garage_radar.py

import math

import pandas as pd

from analyze import risk_scores
from km_wachter import SERVICE_INTERVAL_KM, WARN_AT_PERCENT, needs_service, wear_percent

HISTORY_FILE = "fleet_history.csv"
WARN_KM = SERVICE_INTERVAL_KM * WARN_AT_PERCENT / 100      # km since service at which a car is flagged


def days_until_flag(km_since_service: float, daily_km: float) -> int | None:
    """Return days until the car reaches the warning line (0 = already there), or None if unknown."""
    remaining = WARN_KM - km_since_service
    if remaining <= 0:
        return 0
    if daily_km <= 0:
        return None
    return math.ceil(remaining / daily_km)


def build_fleet(df: pd.DataFrame, intensity: float = 1.0) -> pd.DataFrame:
    """Return the fleet ranked by risk, with data-check flag, due-now flag and forecast.

    intensity scales daily driving: 1.0 = as today, 1.2 = cars driven 20% more.
    A car whose km since service exceeds its odometer is impossible: it is flagged
    "check data" and its km since service is capped at the odometer (an estimate).
    """
    fleet = df.copy()
    fleet["avg_daily_km"] = fleet["avg_daily_km"] * intensity
    fleet["check_data"] = fleet["km_since_service"] > fleet["odometer_km"]
    fleet["km_since_service"] = fleet[["km_since_service", "odometer_km"]].min(axis=1)
    fleet["due_now"] = [
        needs_service({"odometer": row.odometer_km, "last_service_km": row.odometer_km - row.km_since_service})
        for row in fleet.itertuples()
    ]
    fleet["wear_percent"] = [wear_percent(km, SERVICE_INTERVAL_KM) for km in fleet["km_since_service"]]
    fleet["days_to_flag"] = [
        days_until_flag(row.km_since_service, row.avg_daily_km) for row in fleet.itertuples()
    ]
    fleet["risk"] = risk_scores(fleet)
    return fleet.sort_values("risk", ascending=False).reset_index(drop=True)


def cars_hitting_line(fleet: pd.DataFrame, days: int) -> int:
    """Count cars that are not due yet but will reach the warning line within `days` days."""
    soon = fleet["days_to_flag"].between(1, days)
    return int(soon.sum())


def main() -> None:
    fleet = build_fleet(pd.read_csv(HISTORY_FILE))
    print("Garage Radar - top 10 cars by breakdown risk")
    print(fleet[["car_id", "risk", "due_now", "days_to_flag", "check_data"]].head(10).to_string(index=False))
    print(f"\nDue now: {int(fleet['due_now'].sum())} cars")
    print(f"Hit the {WARN_AT_PERCENT}% line within 14 days: {cars_hitting_line(fleet, 14)} cars")
    print(f"Cars with suspect data: {int(fleet['check_data'].sum())}")


if __name__ == "__main__":
    main()
