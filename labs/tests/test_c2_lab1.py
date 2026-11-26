# ros2_robotics_course — labs/tests/test_c2_lab1.py
# Course 2, Lab 1 checks: TODO 1-4 of course_labs/c2_lab1_go_to_goal.py, without the simulator.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ./course check c2_lab1                       # your code
#   COURSE_LAB_SOLUTIONS=1 ./course check c2_lab1   # the reference solution
import importlib
import math
import os
import sys

import pytest

# Use the source tree, so the checks work before and without colcon build.
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'src', 'course_labs'))
if os.environ.get('COURSE_LAB_SOLUTIONS') == '1':
    lab = importlib.import_module('course_labs.solutions.c2_lab1_go_to_goal')
else:
    lab = importlib.import_module('course_labs.c2_lab1_go_to_goal')


# ---- TODO 1 -----------------------------------------------------------------
def test_todo1_distance():
    assert lab.distance(1, 1, 4, 5) == pytest.approx(5.0), \
        'distance from (1, 1) to (4, 5) is 5: sqrt(3*3 + 4*4)'
    assert lab.distance(2, 2, 2, 2) == pytest.approx(0.0), 'same point: distance 0'


# ---- TODO 2 -----------------------------------------------------------------
@pytest.mark.parametrize('a, expected', [
    (0.0, 0.0), (math.pi / 2, math.pi / 2), (3 * math.pi / 2, -math.pi / 2),
    (-3 * math.pi / 2, math.pi / 2), (4 * math.pi + 0.1, 0.1)])
def test_todo2_angle_wrap(a, expected):
    assert lab.angle_wrap(a) == pytest.approx(expected), \
        f'angle_wrap({a:.3f}) must be {expected:.3f}: the same angle, between -pi and +pi'


# ---- TODO 3 -----------------------------------------------------------------
def test_todo3_far_and_facing_the_goal_full_speed():
    v, w = lab.go_to_goal_command(1, 1, 0.0, 9, 1)
    assert v == pytest.approx(lab.MAX_LINEAR), 'far away and facing it: v is limited to MAX_LINEAR'
    assert w == pytest.approx(0.0, abs=1e-9), 'facing the goal: w = 0'


def test_todo3_slows_down_near_the_goal():
    v, _ = lab.go_to_goal_command(5, 5, 0.0, 5.3, 5)
    assert v == pytest.approx(lab.K_LINEAR * 0.3), 'near the goal: v = K_LINEAR * distance'


def test_todo3_goal_on_the_left_turns_first():
    v, w = lab.go_to_goal_command(5, 5, 0.0, 5, 8)
    assert w > 0, 'goal on the left: turn left (w > 0)'
    assert v == pytest.approx(0.0), 'heading error 90 deg > AIM_FIRST: turn on the spot, v = 0'


def test_todo3_heading_error_is_wrapped():
    # the turtle faces 170 deg; the goal direction is -170 deg: turn LEFT 20 deg
    yaw = math.radians(170)
    gx, gy = 5 + math.cos(math.radians(-170)), 5 + math.sin(math.radians(-170))
    _, w = lab.go_to_goal_command(5, 5, yaw, gx, gy)
    assert w == pytest.approx(lab.K_ANGULAR * math.radians(20), rel=1e-3), \
        'w = K_ANGULAR * (wrapped heading error) = K_ANGULAR * 20 deg (in radians)'


def test_todo3_turn_is_limited():
    _, w = lab.go_to_goal_command(5, 5, 0.0, 4, 5.01)
    assert abs(w) <= lab.MAX_ANGULAR + 1e-9, 'limit w with clamp(..., MAX_ANGULAR)'


# ---- TODO 4 -----------------------------------------------------------------
def test_todo4_square():
    pts = [tuple(map(float, p)) for p in lab.square_waypoints(2, 3, 4)]
    assert pts == [(6, 3), (6, 7), (2, 7), (2, 3)], \
        'corners east, north-east, north-west, then back to the start'
