"""Test the functions without ROS and without a robot."""
import math
from types import SimpleNamespace

from simple_avoider.decision import decide
from simple_avoider.scan_tools import nearest

INF, NAN = math.inf, math.nan


def scan(fill=INF, **at):
    """Return a 360 beam scan; b40=0.3 changes beam 40."""
    ranges = [fill] * 360
    for beam, distance in at.items():
        ranges[int(beam[1:])] = distance
    return SimpleNamespace(
        ranges=ranges, angle_min=0.0,
        angle_increment=math.radians(1), range_min=0.12)


def test_nearest_in_each_sector():
    s = scan(b5=0.9, b350=0.4, b40=1.2, b320=0.6)
    assert nearest(s, -20, 20) == 0.4
    assert nearest(s, 20, 60) == 1.2
    assert nearest(s, -60, -20) == 0.6


def test_free_and_blind():
    assert nearest(scan(), -20, 20) == INF
    assert nearest(scan(b0=NAN, b1=0.0, b2=0.05), -20, 20) == INF
    assert nearest(scan(fill=NAN), -20, 20) == 0.0


def test_two_distances():
    assert decide('DRIVE', 0.60, 1.0, 1.0) == 'DRIVE'
    assert decide('LEFT', 0.60, 1.0, 1.0) == 'LEFT'
    assert decide('LEFT', 0.75, 1.0, 1.0) == 'DRIVE'


def test_side_is_chosen_once():
    assert decide('DRIVE', 0.45, 1.2, 0.6) == 'LEFT'
    assert decide('LEFT', 0.45, 0.6, 1.2) == 'LEFT'
    assert decide('DRIVE', 0.45, 0.6, 1.2) == 'RIGHT'


def test_unknown_front_stops():
    assert decide('DRIVE', 0.0, 1.0, 1.0) == 'STOP'
    assert decide('LEFT', 0.0, 1.0, 1.0) == 'STOP'
    assert decide('STOP', INF, 1.0, 1.0) == 'DRIVE'
