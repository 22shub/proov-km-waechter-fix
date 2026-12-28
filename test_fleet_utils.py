# test_fleet_utils.py
from fleet_utils import km_to_miles


def test_km_to_miles_is_the_right_way_round():
    # 100 km is about 62.1 miles (it used to read 160.9).
    assert abs(km_to_miles(100) - 62.137) < 0.01


def test_miles_are_fewer_than_km():
    assert km_to_miles(1000) < 1000
