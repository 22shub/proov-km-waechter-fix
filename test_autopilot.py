# test_autopilot.py
import pandas as pd

from autopilot import build_digest
from garage_radar import build_fleet


def _fleet() -> pd.DataFrame:
    return build_fleet(pd.DataFrame({
        "car_id": ["DUE", "SOON", "FAR", "BAD"],
        "odometer_km": [50000, 50000, 60000, 12445],
        "km_since_service": [13000, 11900, 3000, 16296],     # BAD is impossible
        "avg_daily_km": [100, 100, 150, 130],
        "load_factor": [0.7, 0.5, 0.3, 0.6],
        "age_years": [5, 5, 6, 1],
        "broke_down": [1, 0, 0, 0],
    }))


def test_digest_names_due_and_upcoming_cars_but_not_far_ones():
    digest = build_digest(_fleet())
    assert "DUE" in digest["cars"] and "SOON" in digest["cars"]
    assert "FAR" not in digest["cars"]


def test_digest_counts_match_the_fleet():
    fleet = _fleet()
    digest = build_digest(fleet)
    assert f"{int(fleet['due_now'].sum())} cars are at the 80% service line now" in digest["body"]
    assert "1 more reach it within 14 days" in digest["body"]
    assert digest["subject"] == "Fleet digest: 2 cars due now"      # DUE and BAD (capped, still past the line)


def test_digest_warns_about_suspect_data():
    assert "BAD" in build_digest(_fleet())["body"].split("Check the data")[1]


def test_digest_limits_how_many_cars_it_lists():
    digest = build_digest(_fleet(), top=1)
    assert len(digest["cars"]) == 2                                  # one due + one upcoming
