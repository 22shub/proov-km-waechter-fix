# test_garage_radar.py
import pandas as pd

from garage_radar import build_fleet, cars_hitting_line, days_until_flag


def test_forecast_counts_days_to_the_80_percent_line():
    # The line is at 12,000 km since service. 6,000 km left at 100 km/day = 60 days.
    assert days_until_flag(6000, 100) == 60
    assert days_until_flag(11950, 100) == 1                 # rounds up, never 0 before the line


def test_car_at_or_past_the_line_is_due_today():
    assert days_until_flag(12000, 100) == 0
    assert days_until_flag(15600, 100) == 0


def test_no_driving_means_unknown_forecast():
    assert days_until_flag(5000, 0) is None


def _fleet() -> pd.DataFrame:
    return pd.DataFrame({
        "car_id": ["A", "B", "C"],
        "odometer_km": [50000, 12445, 60000],
        "km_since_service": [11900, 16296, 3000],            # B is impossible: 16,296 > 12,445
        "avg_daily_km": [100, 130, 150],
        "load_factor": [0.5, 0.6, 0.3],
        "age_years": [5, 1, 6],
        "broke_down": [1, 0, 0],
    })


def test_impossible_row_is_flagged_and_capped_not_hidden():
    fleet = build_fleet(_fleet())
    assert len(fleet) == 3                                   # nothing is dropped
    car_b = fleet[fleet["car_id"] == "B"].iloc[0]
    assert car_b["check_data"]
    assert car_b["km_since_service"] == 12445                # capped at the odometer
    assert not fleet[fleet["car_id"] != "B"]["check_data"].any()


def test_due_now_uses_the_real_80_percent_rule():
    fleet = build_fleet(_fleet()).set_index("car_id")
    assert not fleet.loc["A", "due_now"]                     # 11,900 < 12,000
    assert fleet.loc["B", "due_now"]                         # 12,445 >= 12,000
    assert fleet.loc["A", "days_to_flag"] == 1


def test_driving_more_brings_the_line_closer():
    base = build_fleet(_fleet()).set_index("car_id")
    busy = build_fleet(_fleet(), intensity=2.0).set_index("car_id")
    assert busy.loc["C", "days_to_flag"] < base.loc["C", "days_to_flag"]


def test_cars_hitting_line_counts_only_upcoming_cars():
    fleet = build_fleet(_fleet())
    assert cars_hitting_line(fleet, 14) == 1                 # only A; B is already due, C is far away
