# ros2_robotics_course — test/test_open_loop.py
# The force from the model: correct for the same robot, wrong for a different one. No ROS.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
import math

import pytest
from robot_dynamics_py.open_loop import drive, force_for
from robot_dynamics_py.straight_robot import StraightRobot


def speeds(mass, friction):
    rows = drive(StraightRobot(mass, friction), 5.0)
    return rows[200][2], rows[500][2]


def test_three_forces_by_hand():
    assert [force_for(0.0, 0.25), force_for(0.5, 0.25), force_for(0.5, 0.0)] == [5.0, 10.0, 5.0]


def test_the_same_robot_follows_the_plan():
    for _, wanted, real, _ in drive(StraightRobot(), 5.0):
        assert real == pytest.approx(wanted, abs=0.005)


def test_a_load_makes_the_robot_late():
    after_2 = 0.5 * math.exp(-0.5)
    after_5 = 0.5 - (0.5 - after_2) * math.exp(-0.75)
    assert speeds(40.0, 10.0) == pytest.approx((after_2, after_5), abs=0.005)


def test_a_carpet_makes_the_robot_too_slow_forever():
    after_2 = 0.25 + 0.125 * (1 - math.exp(-2))
    after_5 = 0.25 + (after_2 - 0.25) * math.exp(-3)
    assert speeds(20.0, 20.0) == pytest.approx((after_2, after_5), abs=0.005)
