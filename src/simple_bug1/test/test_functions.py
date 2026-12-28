"""Test the functions without ROS and without a robot."""
import math

import pytest
from simple_bug0.behaviors import follow_wall
from simple_bug1.behaviors import follow_side, LEFT, RIGHT, switch
from simple_bug1.memory import Lap


def drive(lap, *points):
    """Drive along points; the goal is (3, 0)."""
    for point in points:
        lap.update(point, math.dist(point, (3, 0)))


def test_follow_side_is_a_mirror():
    forward, turn = follow_wall(2.0, 0.4)
    assert follow_side(2.0, 0.4, RIGHT) == (forward, turn)
    assert follow_side(2.0, 0.4, LEFT) == (forward, -turn)
    assert follow_side(0.3, 0.4, RIGHT) == (0.0, 0.5)
    assert follow_side(0.3, 0.4, LEFT) == (0.0, -0.5)


def test_lap_remembers_the_best_point():
    lap = Lap((0, 0), 3.0)
    drive(lap, (0, 2), (2, 2), (2, 0), (2, -1))
    assert lap.best == (2, 0)
    assert lap.best_distance == pytest.approx(1.0)
    assert lap.best_meters == pytest.approx(6.0)
    assert lap.meters == pytest.approx(7.0)


def test_lap_is_not_complete_at_the_start():
    lap = Lap((0, 0), 3.0)
    assert not lap.complete()
    drive(lap, (0, 0.1))
    assert not lap.complete()
    drive(lap, (0, 2), (2, 2), (2, 0))
    assert not lap.complete()
    drive(lap, (0, 0))
    assert lap.complete()


def test_shorter_side():
    lap = Lap((0, 0), 3.0)
    drive(lap, (0, 2), (2, 2), (2, 0), (0, 0))
    assert lap.shorter_side() == LEFT
    lap = Lap((0, 0), 3.0)
    drive(lap, (2, 0), (2, 2), (0, 2), (0, 0))
    assert lap.shorter_side() == RIGHT


def test_switch():
    lap = Lap((0, 0), 3.0)
    assert switch('GO', 3.0, 1.0, 9.0, None) == 'GO'
    assert switch('GO', 3.0, 0.4, 9.0, None) == 'LAP'
    assert switch('LAP', 3.0, 0.4, 0.4, lap) == 'LAP'
    drive(lap, (0, 2), (2, 2), (2, 0), (0, 0))
    assert switch('LAP', 3.0, 0.4, 0.4, lap) == 'TURN'
    assert switch('TURN', 3.0, 0.4, 2.0, lap) == 'TURN'
    assert switch('TURN', 3.0, 0.4, 0.4, lap) == 'TO Q'
    assert switch('TO Q', 3.0, 0.4, 0.4, lap) == 'TO Q'
    drive(lap, (2, 0))
    assert switch('TO Q', 1.0, 3.0, 0.4, lap) == 'GO'
    assert switch('GO', 1.0, 0.4, 0.4, lap) == 'NO WAY'
    assert switch('NO WAY', 1.0, 0.4, 0.4, lap) == 'NO WAY'
    assert switch('GO', 0.1, 3.0, 0.4, lap) == 'DONE'
