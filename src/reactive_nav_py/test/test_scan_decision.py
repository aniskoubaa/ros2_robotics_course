# ros2_robotics_course — reactive_nav_py/test/test_scan_decision.py
# The decision of lesson "Reading the Laser Scan": drive, turn or stop from three sectors.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.

"""The decision of lesson "Reading the Laser Scan": drive, turn or stop from three sectors."""

import math

import pytest
from reactive_nav_py.scan_decision import decide
from reactive_nav_py.scan_sectors import sector_report


def sector(*ranges):
    """Return the report of one sector that holds these ranges."""
    return sector_report(ranges, 0.0, 0.01, 0.12, 3.5, -180.0, 180.0)


@pytest.mark.parametrize('front, left, right, answer', [
    (sector(2.0, 2.1), sector(1.0), sector(1.0), 'DRIVE'),
    (sector(math.inf, math.inf), sector(1.0), sector(1.0), 'DRIVE'),
    (sector(0.50), sector(1.0), sector(1.0), 'DRIVE'),
    (sector(0.45, 2.5), sector(1.2), sector(0.6), 'TURN LEFT'),
    (sector(0.45, 2.5), sector(0.6), sector(1.2), 'TURN RIGHT'),
    (sector(0.45), sector(math.nan), sector(0.6), 'TURN RIGHT'),
    (sector(math.nan, math.nan), sector(1.0), sector(1.0), 'STOP'),
    (sector(0.01, 0.01), sector(1.0), sector(1.0), 'STOP')])
def test_decide(front, left, right, answer):
    assert decide(front, left, right) == answer
