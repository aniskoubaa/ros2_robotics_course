import math

import pytest
from sensor_msgs.msg import LaserScan
from simple_nearest.nearest import beam_angle, nearest_beam, to_point


def scan(changes):
    msg = LaserScan(angle_min=0.0, angle_increment=math.radians(1), range_min=0.12, range_max=3.5)
    ranges = [math.inf] * 360
    for i, distance in changes.items():
        ranges[i] = distance
    msg.ranges = ranges
    return msg


def test_the_shortest_beam_wins():
    assert nearest_beam(scan({0: 2.0, 90: 1.0, 200: 1.5})) == 90


def test_values_that_are_not_distances_are_skipped():
    assert nearest_beam(scan({10: 0.0, 20: math.nan, 30: 9.0, 40: 2.0})) == 40


def test_an_empty_scan_has_no_nearest_beam():
    assert nearest_beam(scan({})) is None


@pytest.mark.parametrize('i, x, y', [(0, 2, 0), (90, 0, 2), (180, -2, 0), (270, 0, -2)])
def test_front_left_back_right(i, x, y):
    assert to_point(beam_angle(scan({}), i), 2.0) == pytest.approx((x, y), abs=1e-6)
