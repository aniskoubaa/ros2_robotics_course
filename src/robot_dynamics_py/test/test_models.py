# ros2_robotics_course — test/test_models.py
# The two models against hand calculations and the exact formula. No ROS is needed.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
import math

import pytest
from robot_dynamics_py.diff_drive_robot import DiffDriveRobot
from robot_dynamics_py.straight_robot import StraightRobot


def run(robot, force, dt, seconds):
    for _ in range(round(seconds / dt)):
        robot.step(force, dt)
    return robot


def test_three_steps_by_hand():
    robot = StraightRobot()
    rows = [(robot.step(10.0, 1.0), robot.v, robot.x) for _ in range(3)]
    assert rows == [(0.5, 0.5, 0.5), (0.25, 0.75, 1.25), (0.125, 0.875, 2.125)]


@pytest.mark.parametrize('mass, speed', [(20.0, 1 - math.exp(-1)), (40.0, 1 - math.exp(-0.5))])
def test_small_steps_agree_with_the_exact_formula(mass, speed):
    assert run(StraightRobot(mass), 10.0, 0.01, 2.0).v == pytest.approx(speed, abs=0.005)


def test_top_speed_is_force_divided_by_friction():
    assert run(StraightRobot(), 10.0, 0.1, 60.0).v == pytest.approx(1.0)
    assert run(StraightRobot(friction=20.0), 10.0, 0.1, 60.0).v == pytest.approx(0.5)


def test_the_force_is_limited():
    assert StraightRobot().step(100.0, 0.1) == pytest.approx(0.5)
    assert StraightRobot().step(-100.0, 0.1) == pytest.approx(-0.5)


def test_a_too_large_step_gives_a_wrong_answer():
    robot = StraightRobot()
    robot.step(10.0, 5.0)
    assert robot.v == pytest.approx(2.5)        # faster than the top speed
    robot.step(10.0, 5.0)
    assert robot.v == pytest.approx(-1.25)      # and now backward


def test_both_wheels_together_drive_straight():
    robot, straight = DiffDriveRobot(), StraightRobot()
    for _ in range(100):
        robot.step(5.0, 5.0, 0.02)
        straight.step(10.0, 0.02)
    assert (robot.v, robot.x) == pytest.approx((straight.v, straight.x))
    assert (robot.w, robot.y) == (0.0, 0.0)


def test_opposite_wheels_turn_on_the_spot():
    robot = DiffDriveRobot()
    robot.step(-5.0, 5.0, 0.01)
    assert robot.w == pytest.approx(2.4 / 1.2 * 0.01)
    assert (robot.v, robot.x) == (0.0, 0.0)


def test_forces_for_reaches_a_near_speed_in_one_step():
    robot = DiffDriveRobot()
    robot.v, robot.w = 0.5, 0.2
    robot.step(*robot.forces_for(0.502, 0.21, 0.02), 0.02)
    assert (robot.v, robot.w) == pytest.approx((0.502, 0.21))


def test_each_wheel_force_is_limited():
    robot = DiffDriveRobot()
    robot.step(*robot.forces_for(1.0, 0.0, 0.02), 0.02)
    assert robot.v == pytest.approx(10.0 / 20.0 * 0.02)
