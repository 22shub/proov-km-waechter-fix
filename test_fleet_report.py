# test_fleet_report.py
from fleet_report import fleet_summary

SAMPLE = [
    {"id": "VOS-4471", "odometer": 14900, "last_service_km": 0},
    {"id": "VOS-2210", "odometer": 48400, "last_service_km": 45000},
]


def test_summary_counts_due_cars():
    # Only VOS-4471 is nearly worn, so exactly one car is due.
    assert fleet_summary(SAMPLE)["due"] == 1


NO_READING = {"id": "VOS-7788", "odometer": 92000}


def test_summary_does_not_crash_without_last_service_reading():
    # A car with no "last_service_km" (like VOS-7788) must not crash the report.
    summary = fleet_summary(SAMPLE + [NO_READING])
    assert summary["count"] == 3
    assert summary["due"] == 1                      # the unknown car is not flagged


def test_average_wear_is_not_floored():
    fleet = [
        {"id": "A", "odometer": 14900, "last_service_km": 0},
        {"id": "B", "odometer": 3000, "last_service_km": 0},
    ]
    # (99.33 + 20.0) / 2 = 59.67, not a whole number
    assert abs(fleet_summary(fleet)["average_wear"] - 59.67) < 0.01


def test_average_ignores_cars_without_reading():
    # Unknown wear must not drag the average down (or up).
    with_unknown = SAMPLE + [NO_READING]
    assert fleet_summary(with_unknown)["average_wear"] == fleet_summary(SAMPLE)["average_wear"]
