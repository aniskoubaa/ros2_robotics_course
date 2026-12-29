# ros2_robotics_course — reactive_nav_py/test/test_scan_sectors.py
# Sector classification: the review's four cases and the counting rules.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.

"""Sector classification: the review's four cases and the counting rules."""

import math
import struct
from types import SimpleNamespace

import pytest
from reactive_nav_py.avoid_logic import FRONT, LEFT, RIGHT, STOP_DIST
from reactive_nav_py.scan_sectors import (
    BLOCKED, classify_range, CLEAR, INVALID, NO_RETURN, scan_sector, UNKNOWN, VALID)

NAN = float('nan')


def tb3_scan(ranges):
    """
    Build a TurtleBot3 LDS-01 scan as Gazebo sends it: 360 beams.

    The step is 6.28 / 359 rad, stored as float32 in LaserScan, so the
    front sector holds 40 beams (0 to 19 and 340 to 359).
    """
    step = struct.unpack('f', struct.pack('f', 6.28 / 359))[0]
    return SimpleNamespace(ranges=list(ranges), angle_min=0.0,
                           angle_increment=step,
                           range_min=0.12, range_max=3.5)


@pytest.mark.parametrize('r, kind', [
    (1.0, VALID), (0.12, VALID), (3.5, VALID),
    (math.inf, NO_RETURN),
    (NAN, INVALID), (-math.inf, INVALID), (0.01, INVALID), (0.0, INVALID),
    (3.6, INVALID),
])
def test_classify_range(r, kind):
    assert classify_range(r, 0.12, 3.5) == kind


@pytest.mark.parametrize('value, status', [
    (NAN, UNKNOWN),        # laser covered or broken: no evidence
    (0.01, UNKNOWN),       # every beam below range_min
    (math.inf, CLEAR),     # nothing within range_max (REP 117 no-return)
    (0.30, BLOCKED),       # a real obstacle at 0.30 m
])
def test_review_four_cases(value, status):
    front = scan_sector(tb3_scan([value] * 360), *FRONT)
    assert front.status(STOP_DIST) == status


def test_front_has_40_beams_and_counts():
    front = scan_sector(tb3_scan([NAN] * 360), *FRONT)
    assert (front.n_valid, front.n_no_return, front.n_invalid) == (0, 0, 40)
    assert front.nearest == math.inf
    assert not front.known


def test_beams_above_270_degrees_are_on_the_right():
    ranges = [2.0] * 360
    ranges[300] = 0.4            # beam 300 is at about -59 deg: the right sector
    assert scan_sector(tb3_scan(ranges), *RIGHT).nearest == pytest.approx(0.4)
    assert scan_sector(tb3_scan(ranges), *LEFT).nearest == pytest.approx(2.0)


def test_a_few_nan_beams_do_not_hide_a_wall():
    ranges = [0.40] * 360
    for i in (0, 1, 2, 359):      # 4 of 40 front beams invalid
        ranges[i] = NAN
    front = scan_sector(tb3_scan(ranges), *FRONT)
    assert front.known
    assert front.status(STOP_DIST) == BLOCKED


def test_mostly_invalid_sector_is_unknown_even_with_one_far_beam():
    ranges = [NAN] * 360
    ranges[0] = 2.0               # 1 valid beam out of 40
    assert scan_sector(tb3_scan(ranges), *FRONT).status(STOP_DIST) == UNKNOWN


def test_half_known_is_enough():
    ranges = [math.inf] * 360
    for i in list(range(0, 20)):  # 20 invalid, 20 no-return of 40
        ranges[i] = NAN
    assert scan_sector(tb3_scan(ranges), *FRONT).status(STOP_DIST) == CLEAR


def test_old_helper_reproduces_the_bug():
    """The v2 sector_min returned inf (clear) for a sector with no valid beam."""
    def v2_sector_min(scan, lo, hi):
        nearest = math.inf
        for i, r in enumerate(scan.ranges):
            a = math.degrees(scan.angle_min + i * scan.angle_increment)
            a = (a + 180.0) % 360.0 - 180.0
            if not (scan.range_min <= r <= scan.range_max):
                continue
            if lo <= a <= hi:
                nearest = min(nearest, r)
        return nearest

    for value in (NAN, 0.01, math.inf):
        assert v2_sector_min(tb3_scan([value] * 360), *FRONT) == math.inf
