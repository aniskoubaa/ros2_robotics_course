# ros2_robotics_course — bug_algorithms_py/test/test_bugs_in_the_cup.py
# The three Bugs on the cup, in the mini world.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.

"""
The three Bugs on the cup, in the mini world.

Bug0 loops for ever in the cup, Bug1 and Bug2 reach G, and Bug1
drives farther than Bug2. A closed box around G: Bug1 and Bug2 stop and say
UNREACHABLE.
"""

from mini_world import box, cup, run_bug
import pytest

S, G = (0.0, 0.0, 0.0), (5.0, 0.0)


def test_bug0_loops_in_the_cup():
    state, events, stats = run_bug('bug0', cup(), S, G, max_time=300.0)
    assert state != 'DONE'
    assert stats['hits'] >= 3                     # back into the cup again and again
    assert stats['final'][0] < 3.5                # never got past the cup
    assert stats['min_clearance'] > 0.03


def test_bug0_leaves_at_the_opening():
    _, events, _ = run_bug('bug0', cup(), S, G, max_time=120.0)
    leave = next(e for e in events if e.startswith('LEAVE'))
    x = float(leave.split('(')[1].split(',')[0])
    assert 0.8 < x < 1.3                          # the opening of the cup is at x = 1.0


@pytest.mark.parametrize('algorithm', ['bug0', 'bug1', 'bug2'])
def test_every_bug_passes_a_box(algorithm):
    walls = box(-3, -3, 4, 3) + box(1.2, -0.6, 1.8, 0.6)
    state, events, stats = run_bug(algorithm, walls, S, (3.0, 0.0), max_time=600.0)
    assert state == 'DONE', events
    assert stats['min_clearance'] > 0.03


@pytest.mark.parametrize('algorithm', ['bug1', 'bug2'])
def test_bug1_bug2_reach_g(algorithm):
    state, events, stats = run_bug(algorithm, cup(), S, G, max_time=600.0)
    assert state == 'DONE', events
    assert stats['min_clearance'] > 0.03


def test_bug1_drives_farther_than_bug2():
    _, _, s1 = run_bug('bug1', cup(), S, G, max_time=600.0)
    _, _, s2 = run_bug('bug2', cup(), S, G, max_time=600.0)
    assert s1['path'] > s2['path']


@pytest.mark.parametrize('algorithm', ['bug1', 'bug2'])
def test_goal_in_a_closed_box_is_unreachable(algorithm):
    walls = box(-3, -3, 5, 3) + box(1.0, -1.0, 3.0, 1.0)
    state, events, stats = run_bug(algorithm, walls, S, (2.0, 0.0), max_time=600.0)
    assert state == 'UNREACHABLE', events
    assert stats['min_clearance'] > 0.03


@pytest.mark.parametrize('walls, goal, way', [
    (box(-3, -3, 4, 3) + box(1.2, -0.6, 1.8, 0.6), (3.0, 0.0), 'going on'),
    (cup(), G, 'going back'),
])
def test_bug1_returns_to_q_the_shorter_way(walls, goal, way):
    # After the lap, Bug1 goes to Q along the shorter part of the lap.
    _, events, _ = run_bug('bug1', walls, S, goal, max_time=600.0)
    lap = next(e for e in events if e.startswith('LAP'))
    assert lap.endswith(way), lap
