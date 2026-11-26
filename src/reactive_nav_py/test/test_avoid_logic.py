# ros2_robotics_course — reactive_nav_py/test/test_avoid_logic.py
# The decision rule: hysteresis boundaries, the UNKNOWN gate, the turn side.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.

"""The decision rule: hysteresis boundaries, the UNKNOWN gate, the turn side."""

import math

import pytest
from reactive_nav_py.avoid_logic import (
    Avoider, FORWARD, FORWARD_SPEED, TURN, TURN_SPEED)
from reactive_nav_py.scan_sectors import SectorReport


def known(nearest):
    """Return a sector with 41 valid beams whose nearest range is `nearest`."""
    if nearest == math.inf:
        return SectorReport(math.inf, 0, 41, 0)
    return SectorReport(nearest, 41, 0, 0)


UNKNOWN_SECTOR = SectorReport(math.inf, 0, 0, 41)
OPEN = known(2.0)


@pytest.mark.parametrize('front, state', [
    (0.49, TURN), (0.50, FORWARD), (0.51, FORWARD)])
def test_forward_boundaries(front, state):
    a = Avoider()
    a.step(known(front), OPEN, OPEN)
    assert a.state == state


@pytest.mark.parametrize('front, state', [
    (0.70, TURN), (0.71, FORWARD), (0.60, TURN)])
def test_turn_boundaries(front, state):
    a = Avoider()
    a.step(known(0.30), OPEN, OPEN)          # enter TURN
    assert a.state == TURN
    a.step(known(front), OPEN, OPEN)
    assert a.state == state


def test_commands():
    a = Avoider()
    assert a.step(known(1.0), OPEN, OPEN)[:2] == (FORWARD_SPEED, 0.0)
    assert a.step(known(0.3), OPEN, OPEN)[:2] == (0.0, TURN_SPEED)


def test_side_chosen_once():
    a = Avoider()
    v, w, _ = a.step(known(0.3), known(0.4), known(1.5))   # right more open
    assert w == -TURN_SPEED
    v, w, _ = a.step(known(0.4), known(1.5), known(0.4))   # now left looks better
    assert w == -TURN_SPEED                                 # still right


def test_unknown_side_is_avoided():
    a = Avoider()
    _, w, _ = a.step(known(0.3), UNKNOWN_SECTOR, known(0.6))
    assert w == -TURN_SPEED


@pytest.mark.parametrize('start_in_turn', [False, True])
def test_unknown_front_stops_and_keeps_state(start_in_turn):
    a = Avoider()
    if start_in_turn:
        a.step(known(0.3), OPEN, OPEN)
    before = a.state
    v, w, reason = a.step(UNKNOWN_SECTOR, OPEN, OPEN)
    assert (v, w) == (0.0, 0.0)
    assert reason.startswith('UNKNOWN: front')
    assert '41 invalid' in reason
    assert a.state == before


def test_all_no_return_front_drives():
    a = Avoider()
    v, w, reason = a.step(known(math.inf), OPEN, OPEN)
    assert (v, w) == (FORWARD_SPEED, 0.0)
    assert reason == 'FORWARD: front inf m'
