# ros2_robotics_course — test/test_closed_loop.py
# With feedback, a load and a carpet are corrected; a small error stays on the carpet. No ROS.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
import pytest
from robot_dynamics_py import closed_loop, open_loop
from robot_dynamics_py.straight_robot import StraightRobot


def last_speed(module, mass, friction):
    return module.drive(StraightRobot(mass, friction), 5.0)[-1][2]


def test_the_same_robot_still_follows_the_plan():
    assert last_speed(closed_loop, 20.0, 10.0) == pytest.approx(0.5, abs=0.001)


def test_a_load_is_corrected():
    assert last_speed(open_loop, 40.0, 10.0) < 0.42
    assert last_speed(closed_loop, 40.0, 10.0) == pytest.approx(0.5, abs=0.005)


def test_on_a_carpet_a_small_error_stays():
    # 5 + 100 * (0.5 - v) = 20 * v, so v = 55 / 120
    assert last_speed(closed_loop, 20.0, 20.0) == pytest.approx(55 / 120, abs=0.001)


def test_without_gain_it_is_the_open_loop():
    rows = closed_loop.drive(StraightRobot(40.0), 5.0, gain=0.0)
    assert rows == open_loop.drive(StraightRobot(40.0), 5.0)
