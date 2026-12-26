# ros2_robotics_course — labs/tests/test_c2_project1.py
# Course 2, Project 1 checks: TODO 1-5 of course_labs/c2_project1_square.py, without the robot.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ./course check c2_project1                          # your code
#   COURSE_LAB_SOLUTIONS=1 ./course check c2_project1   # the reference solution
import importlib
import math
import os
import sys

import pytest

# Use the source tree, so the checks work before and without colcon build.
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'src', 'course_labs'))
if os.environ.get('COURSE_LAB_SOLUTIONS') == '1':
    lab = importlib.import_module('course_labs.solutions.c2_project1_square')
else:
    lab = importlib.import_module('course_labs.c2_project1_square')


# ---- TODO 1 -----------------------------------------------------------------
def test_todo1_distance():
    assert lab.distance(1, 1, 4, 5) == pytest.approx(5.0), \
        'distance from (1, 1) to (4, 5) is 5: sqrt(3*3 + 4*4)'


# ---- TODO 2 -----------------------------------------------------------------
@pytest.mark.parametrize('goal, theta, expected', [
    (90, 0, 90), (0, 90, -90), (180, -179, -1), (270, -91, 1), (360, 2, -2)])
def test_todo2_angle_error(goal, theta, expected):
    e = math.degrees(lab.angle_error(math.radians(goal), math.radians(theta)))
    assert e == pytest.approx(expected), \
        f'goal {goal} deg, theta {theta} deg: the turn that is left is {expected} deg'


# ---- TODO 3 -----------------------------------------------------------------
def test_todo3_far_away_full_speed():
    v, w = lab.straight_command(1.0, 0.0)
    assert v == pytest.approx(lab.MAX_SPEED), 'far away: v is limited to MAX_SPEED'
    assert w == pytest.approx(0.0), 'the direction is correct: w = 0'


def test_todo3_slows_down_near_the_corner():
    v, _ = lab.straight_command(0.1, 0.0)
    assert v == pytest.approx(lab.K_DISTANCE * 0.1), 'near the corner: v = K_DISTANCE * distance'


def test_todo3_keeps_the_direction():
    _, w = lab.straight_command(1.0, 0.1)
    assert w == pytest.approx(lab.K_ANGLE * 0.1), 'w = K_ANGLE * error'
    _, w = lab.straight_command(1.0, 3.0)
    assert w == pytest.approx(lab.MAX_TURN), 'w is limited to MAX_TURN'


# ---- TODO 4 -----------------------------------------------------------------
@pytest.mark.parametrize('error, factor', [(1.5, None), (-1.5, None), (0.1, 0.1)])
def test_todo4_turn_in_place(error, factor):
    v, w = lab.turn_command(error)
    assert v == pytest.approx(0.0), 'turn in place: v = 0'
    expected = lab.K_ANGLE * factor if factor else math.copysign(lab.MAX_TURN, error)
    assert w == pytest.approx(expected), 'w = K_ANGLE * error, limited to MAX_TURN'


# ---- TODO 5 -----------------------------------------------------------------
@pytest.mark.parametrize('state, side, left, error, expected', [
    ('straight', 0, 0.5, 0.0, ('straight', 0)), ('straight', 0, 0.001, 0.0, ('turn', 0)),
    ('straight', 0, -0.01, 0.0, ('turn', 0)), ('turn', 0, 0.0, 1.0, ('turn', 0)),
    ('turn', 0, 0.0, -1.0, ('turn', 0)), ('turn', 0, 0.0, 0.001, ('straight', 1)),
    ('turn', 3, 0.0, 0.001, ('done', 3))])
def test_todo5_next_step(state, side, left, error, expected):
    assert tuple(lab.next_step(state, side, left, error)) == expected, \
        f'{state}, side {side}, {left} m left, error {error} rad: expected {expected}'
