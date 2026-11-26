# ros2_robotics_course — bug_algorithms_py/test/test_bug2_logic.py
# Bug2 state transitions on scripted inputs, then whole runs in mini_world.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.

"""Bug2 state transitions on scripted inputs, then whole runs in mini_world."""

import math

from bug_algorithms_py.bug2_logic import Bug2
from bug_algorithms_py.bug_common import (
    dist_to_mline, DONE, FOLLOW_WALL, GO_TO_GOAL, UNREACHABLE, wrap,
    yaw_from_quaternion)
from mini_world import box, run_bug2
import pytest
from reactive_nav_py.scan_sectors import SectorReport


def near(r):
    """Return a known sector (41 valid beams) whose nearest range is r."""
    return SectorReport(r, 41, 0, 0)


FREE = SectorReport(math.inf, 0, 41, 0)        # all no-return: nothing in range
BLIND = SectorReport(math.inf, 0, 0, 41)       # all invalid: UNKNOWN
GOAL = (3.0, 0.0)


def test_helpers():
    assert wrap(math.radians(350)) == pytest.approx(math.radians(-10))
    q = (0.0, 0.0, math.sin(0.6 / 2), math.cos(0.6 / 2))
    assert yaw_from_quaternion(*q) == pytest.approx(0.6)
    assert dist_to_mline((0, 0), (3, 0), (1.5, 0.3)) == pytest.approx(0.3)
    assert dist_to_mline((0, 0), (3, 0), (4.0, 0.0)) == pytest.approx(1.0)  # beyond G


def test_drive_hit_follow_leave_done():
    bug = Bug2(GOAL)
    v, w, r = bug.step((0.0, 0.0, 0.0), FREE, FREE)
    assert bug.state == GO_TO_GOAL and v > 0 and r.startswith('GO_TO_GOAL')

    v, w, r = bug.step((0.8, 0.0, 0.0), near(0.40), FREE)           # hit
    assert bug.state == FOLLOW_WALL and r.startswith('HIT')
    assert bug.hit == (0.8, 0.0) and bug.hit_dist == pytest.approx(2.2)
    assert (v, w) == (0.0, 0.6)                                       # turn left

    bug.step((1.2, 0.6, 0.0), near(1.0), near(0.35))                  # along the wall
    v, w, r = bug.step((1.9, 0.6, 0.0), near(1.0), near(0.35))
    assert bug.state == FOLLOW_WALL and r.startswith('FOLLOW_WALL')

    v, w, r = bug.step((2.0, 0.05, -1.57), near(1.0), near(0.35))     # m-line, closer
    assert bug.state == GO_TO_GOAL and r.startswith('LEAVE') and (v, w) == (0.0, 0.0)

    v, w, r = bug.step((2.9, 0.0, 0.0), FREE, FREE)
    assert bug.state == DONE and (v, w) == (0.0, 0.0)
    assert bug.step((2.9, 0.0, 0.0), FREE, FREE)[:2] == (0.0, 0.0)    # stays stopped


def test_no_leave_at_h_itself():
    bug = Bug2(GOAL)
    bug.step((0.0, 0.0, 0.0), FREE, FREE)
    bug.step((0.8, 0.0, 0.0), near(0.4), FREE)
    bug.step((0.8, 0.0, 1.5), near(1.0), near(0.35))   # still at H, on the m-line
    assert bug.state == FOLLOW_WALL


def test_m_line_but_not_closer_is_no_leave():
    bug = Bug2(GOAL)
    bug.step((0.0, 0.0, 0.0), FREE, FREE)
    bug.step((0.8, 0.0, 0.0), near(0.4), FREE)
    bug.step((0.8, 0.7, 0.0), near(1.0), near(0.35))   # armed: 0.7 m from H
    bug.step((0.3, 0.0, 0.0), near(1.0), near(0.35))   # on the m-line, farther: no
    assert bug.state == FOLLOW_WALL


def test_unreachable_back_at_h():
    bug = Bug2(GOAL)
    bug.step((0.0, 0.0, 0.0), FREE, FREE)
    bug.step((0.8, 0.0, 0.0), near(0.4), FREE)          # H = (0.8, 0)
    bug.step((0.8, 0.10, 1.5), near(1.0), near(0.35))   # near H, not armed: go on
    assert bug.state == FOLLOW_WALL
    bug.step((1.0, 1.2, 0.0), near(1.0), near(0.35))    # far away: armed
    bug.step((0.7, -1.2, 3.1), near(1.0), near(0.35))   # other side, off the m-line
    v, w, r = bug.step((0.75, 0.1, 1.5), near(1.0), near(0.35))   # back near H
    assert bug.state == UNREACHABLE and (v, w) == (0.0, 0.0)
    assert r.startswith('UNREACHABLE')
    assert bug.step((0.75, 0.1, 1.5), FREE, FREE)[:2] == (0.0, 0.0)


def test_turning_toward_g_is_not_a_hit():
    bug = Bug2(GOAL)
    v, w, r = bug.step((0.0, 0.0, math.pi), near(0.30), FREE)   # facing away from G
    assert bug.state == GO_TO_GOAL and v == 0.0 and w != 0.0


@pytest.mark.parametrize('state_setup', ['go', 'follow'])
def test_unknown_front_stops(state_setup):
    bug = Bug2(GOAL)
    bug.step((0.0, 0.0, 0.0), FREE, FREE)
    if state_setup == 'follow':
        bug.step((0.8, 0.0, 0.0), near(0.4), FREE)
    before = bug.state
    v, w, r = bug.step((0.9, 0.0, 0.0), BLIND, FREE)
    assert (v, w) == (0.0, 0.0) and r.startswith('UNKNOWN: front') and bug.state == before


def test_unknown_right_stops_but_no_return_is_wall_lost():
    bug = Bug2(GOAL)
    bug.step((0.0, 0.0, 0.0), FREE, FREE)
    bug.step((0.8, 0.0, 0.0), near(0.4), FREE)
    v, w, r = bug.step((0.8, 0.3, 1.5), near(1.0), BLIND)
    assert (v, w) == (0.0, 0.0) and r.startswith('UNKNOWN: right')
    v, w, r = bug.step((0.8, 0.3, 1.5), near(1.0), FREE)        # +inf: wall lost
    assert (v, w) == (0.10, -0.2)


def test_world_box_reaches_goal_without_contact():
    walls = box(-3, -3, 4, 3) + box(1.2, -0.6, 1.8, 0.6)
    state, events, stats = run_bug2(walls, (0.0, 0.0, 0.0), (3.0, 0.0))
    labels = [e.split(':')[0] for e in events]
    assert state == DONE
    assert labels == ['GO_TO_GOAL', 'HIT', 'FOLLOW_WALL', 'LEAVE', 'GO_TO_GOAL', 'DONE']
    assert stats['min_clearance'] > 0.03


def test_world_small_pillar():
    walls = box(-3, -3, 5, 3) + box(1.3, -0.15, 1.6, 0.15)
    state, events, stats = run_bug2(walls, (0.0, 0.0, 0.0), (3.0, 0.0))
    assert state == DONE and stats['min_clearance'] > 0.03


def test_world_goal_inside_closed_box_is_unreachable():
    walls = box(-3, -3, 5, 3) + box(1.0, -1.0, 3.0, 1.0)
    state, events, stats = run_bug2(walls, (0.0, 0.0, 0.0), (2.0, 0.0))
    assert state == UNREACHABLE
    assert [e.split(':')[0] for e in events] == [
        'GO_TO_GOAL', 'HIT', 'FOLLOW_WALL', 'UNREACHABLE']
    assert stats['min_clearance'] > 0.03
