"""Test the functions without ROS and without a robot."""
import math
from types import SimpleNamespace

import pytest
from simple_bug0.behaviors import follow_wall, go_to_goal, switch
from simple_bug0.measure import nearest, to_goal


def scan(fill=math.inf, **at):
    """Return a 360 beam scan; b40=0.3 changes beam 40."""
    ranges = [fill] * 360
    for beam, distance in at.items():
        ranges[int(beam[1:])] = distance
    return SimpleNamespace(
        ranges=ranges, angle_min=0.0,
        angle_increment=math.radians(1), range_min=0.12)


def test_to_goal():
    assert to_goal((0, 0, 0), (3, 4)) == pytest.approx((5.0, 53.13), abs=0.01)
    assert to_goal((0, 0, math.pi / 2), (3, 0)) == pytest.approx((3.0, -90.0))
    assert to_goal((0, 0, 3.0), (-1, -0.1))[1] == pytest.approx(13.8, abs=0.1)


def test_nearest_in_each_direction():
    s = scan(b5=0.9, b350=0.4, b270=0.6, b178=1.5, b182=1.2)
    assert nearest(s, 0, 20) == 0.4
    assert nearest(s, -90, 40) == 0.6
    assert nearest(s, 175, 15) == 1.2
    assert nearest(s, -175, 15) == 1.2
    assert nearest(s, 90, 20) == math.inf


def test_unknown_is_near():
    assert nearest(scan(fill=math.nan), 0, 20) == 0.0
    assert switch('GO', 3.0, 0.0) == 'FOLLOW'
    assert switch('FOLLOW', 3.0, 0.0) == 'FOLLOW'


def test_go_to_goal():
    assert go_to_goal(90) == (0.0, 0.5)
    assert go_to_goal(-90) == (0.0, -0.5)
    assert go_to_goal(0) == (0.18, 0.0)


def test_follow_wall():
    assert follow_wall(0.4, 0.4) == (0.0, 0.5)
    assert follow_wall(2.0, 1.5) == (0.12, -0.3)
    assert follow_wall(2.0, 0.35)[1] > 0
    assert follow_wall(2.0, 0.55)[1] < 0


def test_one_view_decides_both():
    assert switch('GO', 4.0, 1.0) == 'GO'
    assert switch('FOLLOW', 4.0, 1.0) == 'FOLLOW'


def test_switch():
    assert switch('GO', 2.2, 0.45) == 'FOLLOW'
    assert switch('FOLLOW', 2.4, 0.76) == 'FOLLOW'
    assert switch('FOLLOW', 2.1, 2.6) == 'GO'
    assert switch('FOLLOW', 1.0, 1.2) == 'GO'
    assert switch('GO', 0.1, 0.9) == 'DONE'
