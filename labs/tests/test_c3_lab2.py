# ros2_robotics_course — labs/tests/test_c3_lab2.py
# Course 3, Lab 2 checks: TODO 1-5 of course_labs/c3_lab2_navigate.py, without the simulator.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ./course check c3_lab2                          # your code
#   COURSE_LAB_SOLUTIONS=1 ./course check c3_lab2   # the reference solution
import importlib
import math
import os
import sys

from action_msgs.msg import GoalStatus
import pytest

# Use the source tree, so the checks work before and without colcon build.
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'src', 'course_labs'))
if os.environ.get('COURSE_LAB_SOLUTIONS') == '1':
    lab = importlib.import_module('course_labs.solutions.c3_lab2_navigate')
else:
    lab = importlib.import_module('course_labs.c3_lab2_navigate')


# ---- TODO 1 -----------------------------------------------------------------
def test_todo1_cell_of_lesson_5a():
    assert lab.world_to_cell(2.05, 1.05, -5.0, -3.0, 0.1) == (70, 40), \
        'lesson 5a: origin (-5, -3), resolution 0.1, point (2.05, 1.05) is cell (70, 40)'


def test_todo1_origin_is_cell_0_0():
    assert lab.world_to_cell(-1.22, -2.365, -1.22, -2.365, 0.05) == (0, 0)


def test_todo1_negative_side_rounds_down():
    assert lab.world_to_cell(-0.01, -0.01, 0.0, 0.0, 0.05) == (-1, -1), \
        'a point left of / below the origin is OUTSIDE the map: use math.floor, not int()'


# ---- TODO 2 -----------------------------------------------------------------
#  row 1:   0  100   -1
#  row 0:   0    0   49        (data is stored row 0 first)
DATA = [0, 0, 49, 0, 100, -1]


@pytest.mark.parametrize('col, row, expected', [
    (0, 0, True), (2, 0, True), (1, 1, False), (2, 1, False),
    (-1, 0, False), (3, 0, False), (0, 2, False), (0, -1, False)])
def test_todo2_is_free(col, row, expected):
    assert lab.is_free(DATA, 3, 2, col, row) is expected, \
        f'cell ({col}, {row}) of the 3 x 2 test map should be {"free" if expected else "NOT free"}'


# ---- TODO 3 -----------------------------------------------------------------
@pytest.mark.parametrize('yaw, z, w', [
    (0.0, 0.0, 1.0), (math.pi / 2, math.sqrt(0.5), math.sqrt(0.5)),
    (math.pi, 1.0, 0.0), (-math.pi / 2, -math.sqrt(0.5), math.sqrt(0.5))])
def test_todo3_yaw_to_quaternion(yaw, z, w):
    assert lab.yaw_to_quaternion(yaw) == pytest.approx((z, w), abs=1e-9)


# ---- TODO 4 -----------------------------------------------------------------
def test_todo4_result_names():
    assert lab.result_name(GoalStatus.STATUS_SUCCEEDED) == 'SUCCEEDED'
    assert lab.result_name(GoalStatus.STATUS_ABORTED) == 'ABORTED'
    assert lab.result_name(GoalStatus.STATUS_CANCELED) == 'CANCELED'
    assert lab.result_name(GoalStatus.STATUS_EXECUTING) == 'UNKNOWN'


# ---- TODO 5 -----------------------------------------------------------------
def test_todo5_summary():
    runs = [{'result': 'SUCCEEDED', 'time_s': 10.0},
            {'result': 'ABORTED', 'time_s': 40.0},
            {'result': 'SUCCEEDED', 'time_s': 20.0},
            {'result': 'SKIPPED', 'time_s': 0.0}]
    s = lab.summarize(runs)
    assert (s['goals'], s['succeeded'], s['failed']) == (4, 2, 2)
    assert s['success_rate'] == pytest.approx(0.5)
    assert s['mean_time_s'] == pytest.approx(15.0), 'the mean counts the SUCCEEDED runs only'


def test_todo5_no_runs():
    s = lab.summarize([])
    assert s['goals'] == 0 and s['success_rate'] == 0.0 and s['mean_time_s'] == 0.0
