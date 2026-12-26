# ros2_robotics_course — labs/tests/test_c2_project2.py
# Course 2, Project 2 checks: TODO 1-8 of the package my_robot_driver_py, without the robot.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ./course check c2_project2                          # your code
#   COURSE_LAB_SOLUTIONS=1 ./course check c2_project2   # the reference solution
import math
import os
import sys

import pytest
import yaml

SRC = os.path.join(os.path.dirname(__file__), '..', '..', 'src')
PKG = os.path.join(SRC, 'my_robot_driver_py')
if os.environ.get('COURSE_LAB_SOLUTIONS') == '1':
    PKG = os.path.join(SRC, 'course_labs', 'course_labs', 'solutions', 'c2_project2')
sys.path.insert(0, PKG)

from my_robot_driver_py import kinematics as k      # noqa: E402
from my_robot_driver_py import protocol             # noqa: E402

R, L = 0.04, 0.24


# ---- protocol.py ------------------------------------------------------------
@pytest.mark.parametrize('speeds, line', [((1671, -1671), b'V 1671 -1671\n'), ((0, 0), b'V 0 0\n')])
def test_todo1_encode_command(speeds, line):
    assert protocol.encode_command(*speeds) == line


def test_todo2_decode_answer():
    a = protocol.decode_answer('S 5230 32100 -31950 11840')
    assert a is not None, 'this line is good'
    assert tuple(a[:3]) == (5230, 32100, -31950) and a[3] == pytest.approx(11.84), 'the last number is volts'


@pytest.mark.parametrize('line', ['', 'S 52', 'S 5230 3x 7 11840', 'V 1 2 3 4', 'S 1 2 3 4 5'])
def test_todo2_damaged_line(line):
    if protocol.decode_answer('S 5230 32100 -31950 11840') is None:
        pytest.fail('first decode a good line')
    assert protocol.decode_answer(line) is None, 'a damaged line gives None'


# ---- kinematics.py ----------------------------------------------------------
@pytest.mark.parametrize('v, w, left, right', [
    (0.3, 0.0, 7.5, 7.5), (0.0, 1.0, -3.0, 3.0), (0.2, -0.5, 6.5, 3.5)])
def test_todo3_inverse(v, w, left, right):
    assert k.inverse(v, w, R, L) == pytest.approx((left, right))


@pytest.mark.parametrize('left, right, v, w', [
    (7.5, 7.5, 0.3, 0.0), (-3.0, 3.0, 0.0, 1.0), (6.5, 3.5, 0.2, -0.5)])
def test_todo4_forward(left, right, v, w):
    assert k.forward(left, right, R, L) == pytest.approx((v, w))


@pytest.mark.parametrize('speeds, expected', [
    ((5.0, -8.0), (5.0, -8.0)), ((10.0, 30.0), (5.0, 15.0)), ((-30.0, 10.0), (-15.0, 5.0)), ((0, 0), (0, 0))])
def test_todo5_limit_speeds(speeds, expected):
    assert k.limit_speeds(*speeds, 15.0) == pytest.approx(expected), 'the same factor for both wheels'


@pytest.mark.parametrize('new, old, expected', [
    (120, 100, 20), (100, 120, -20), (-32766, 32760, 10), (32760, -32766, -10)])
def test_todo6_counter_difference(new, old, expected):
    assert k.counter_difference(new, old) == expected, 'the counter has 16 bits'


def test_todo7_integrate():
    assert k.integrate(1.0, 2.0, math.pi / 2, 0.5, 0.0, 0.1) == pytest.approx((1.0, 2.05, math.pi / 2))
    x, y, theta = k.integrate(0.0, 0.0, math.pi - 0.01, 0.0, 1.0, 0.05)
    assert theta == pytest.approx(-math.pi + 0.04), 'theta stays between -pi and +pi'


# ---- config/robot.yaml ------------------------------------------------------
@pytest.mark.parametrize('name, value', [
    ('wheel_radius', 0.04), ('wheel_distance', 0.24), ('ticks_per_turn', 1400), ('max_wheel_speed', 15.0)])
def test_todo8_numbers(name, value):
    with open(os.path.join(PKG, 'config', 'robot.yaml')) as f:
        numbers = yaml.safe_load(f)['robot_driver']['ros__parameters']
    assert numbers[name] == pytest.approx(value, rel=0.01), f'{name}: read the data sheet, and the unit'
