# test_radar_server.py
from radar_server import fleet_payload


def test_payload_has_all_cars_and_the_real_rules():
    payload = fleet_payload()
    assert payload["summary"]["cars"] == 120 == len(payload["cars"])
    assert payload["rule"]["interval_km"] == 15000
    assert payload["rule"]["warn_percent"] == 80


def test_payload_is_ranked_by_risk_and_keeps_suspect_cars():
    cars = fleet_payload()["cars"]
    risks = [car["risk"] for car in cars]
    assert risks == sorted(risks, reverse=True)
    suspect = {car["car_id"] for car in cars if car["check_data"]}
    assert suspect == {"VOS-1032", "VOS-1130", "VOS-1479", "VOS-1633"}


def test_more_driving_brings_more_cars_to_the_line():
    calm = fleet_payload(intensity=1.0)["summary"]["hitting_line"]
    busy = fleet_payload(intensity=2.0)["summary"]["hitting_line"]
    assert busy > calm
