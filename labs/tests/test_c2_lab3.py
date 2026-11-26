# ros2_robotics_course — labs/tests/test_c2_lab3.py
# Course 2, Lab 3 checks: TODO 1-4 of course_labs/c2_lab3_bug2.py, without the simulator.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ./course check c2_lab3                          # your code
#   COURSE_LAB_SOLUTIONS=1 ./course check c2_lab3   # the reference solution
import importlib
import math
import os
import pathlib
import sys

import pytest

SRC = pathlib.Path(__file__).resolve().parents[2] / 'src'
for pkg in ('course_labs', 'reactive_nav_py', 'bug_algorithms_py'):
    sys.path.insert(0, str(SRC / pkg))
sys.path.insert(0, str(SRC / 'bug_algorithms_py' / 'test'))      # the mini world
PKG = 'course_labs.solutions' if os.environ.get('COURSE_LAB_SOLUTIONS') == '1' else 'course_labs'
lab = importlib.import_module(PKG + '.c2_lab3_bug2')


# ---- TODO 1 -------------------------------------------------------------------
def test_todo1_on_the_line():
    assert lab.dist_to_mline((0, 0), (5, 0), (2.0, 0.0)) == pytest.approx(0.0)
    assert lab.dist_to_mline((0, 0), (5, 0), (2.0, 0.3)) == pytest.approx(0.3)


def test_todo1_it_is_a_segment():
    assert lab.dist_to_mline((0, 0), (5, 0), (6.0, 0.0)) == pytest.approx(1.0), \
        'beyond G the closest point is G itself: limit t to 0..1'
    assert lab.dist_to_mline((0, 0), (5, 0), (-1.0, 0.0)) == pytest.approx(1.0), \
        'behind S the closest point is S'


def test_todo1_slanted_line():
    assert lab.dist_to_mline((0, 0), (2, 2), (0, 2)) == pytest.approx(math.sqrt(2))


# ---- TODO 2 -------------------------------------------------------------------
def test_todo2_wall_ahead_turns_left():
    assert lab.follow_wall(0.5, 0.35) == (0.0, 0.6)


def test_todo2_wall_lost_arcs_right():
    assert lab.follow_wall(2.0, math.inf) == (0.10, -0.2)


def test_todo2_p_controller():
    v, w = lab.follow_wall(2.0, 0.35)
    assert (v, w) == (0.12, pytest.approx(0.0)), 'at WALL_DIST: straight'
    v, w = lab.follow_wall(2.0, 0.25)
    assert w == pytest.approx(0.15) and w > 0, 'too close on the right: turn LEFT (omega > 0)'
    v, w = lab.follow_wall(2.0, 0.75)
    assert w == pytest.approx(-0.6) and w < 0, 'too far: turn right, toward the wall'
    v, w = lab.follow_wall(2.0, -5.0)
    assert w == pytest.approx(lab.W_MAX), 'limit omega with clamp(omega, W_MAX)'


# ---- TODO 3 and 4 -------------------------------------------------------------
@pytest.mark.parametrize('armed, line, d, hit, leave', [
    (True, 0.02, 1.2, 2.4, True),
    (False, 0.02, 1.2, 2.4, False),     # not armed: still at H
    (True, 0.30, 1.2, 2.4, False),      # off the m-line
    (True, 0.02, 2.35, 2.4, False),     # on the m-line but not closer by 0.10 m
    (True, 0.02, 3.0, 2.4, False),      # on the m-line, farther: the near side again
])
def test_todo3_should_leave(armed, line, d, hit, leave):
    assert lab.should_leave(armed, line, d, hit) is leave


@pytest.mark.parametrize('armed, from_hit, back', [
    (True, 0.1, True), (False, 0.1, False), (True, 0.5, False)])
def test_todo4_back_at_hit(armed, from_hit, back):
    assert lab.is_back_at_hit(armed, from_hit) is back


# ---- the whole Bug2 in the mini world (lesson 8a's cup) ---------------------------
def run(goal, walls, max_time=600.0):
    from mini_world import scan_at
    from reactive_nav_py.scan_sectors import scan_sector
    x, y, yaw, t = 0.0, 0.0, 0.0, 0.0
    bug = lab.Bug2(goal)
    while t < max_time and bug.state not in ('DONE', 'UNREACHABLE'):
        s = scan_at(x, y, yaw, walls)
        v, w, _ = bug.step((x, y, yaw), scan_sector(s, *lab.FRONT), scan_sector(s, *lab.RIGHT))
        for _ in range(10):
            x, y = x + v * math.cos(yaw) * 0.02, y + v * math.sin(yaw) * 0.02
            yaw = math.atan2(math.sin(yaw + w * 0.02), math.cos(yaw + w * 0.02))
        t += 0.2
    return bug.state


def test_whole_bug2_goes_round_the_cup():
    from mini_world import cup
    assert run((5.0, 0.0), cup()) == 'DONE'


def test_whole_bug2_gives_up_on_the_closed_box():
    from mini_world import box
    assert run((2.0, 0.0), box(-3, -3, 5, 3) + box(1.0, -1.0, 3.0, 1.0)) == 'UNREACHABLE'
