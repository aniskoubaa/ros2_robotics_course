# ros2_robotics_course — labs/tests/test_c2_lab2.py
# Course 2, Lab 2 checks: TODO 1-3 of course_labs/c2_lab2_avoider.py, without the simulator.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ./course check c2_lab2                          # your code
#   COURSE_LAB_SOLUTIONS=1 ./course check c2_lab2   # the reference solution
import importlib
import math
import os
import pathlib
import sys
from types import SimpleNamespace

import pytest

# Use the source tree, so the checks work before and without colcon build.
SRC = pathlib.Path(__file__).resolve().parents[2] / 'src'
for pkg in ('course_labs', 'reactive_nav_py'):
    sys.path.insert(0, str(SRC / pkg))
PKG = 'course_labs.solutions' if os.environ.get('COURSE_LAB_SOLUTIONS') == '1' else 'course_labs'
lab = importlib.import_module(PKG + '.c2_lab2_avoider')

NAN = float('nan')


def scan(default=math.inf, n=360, angle_min=0.0):
    """A TurtleBot3-shaped scan: 360 beams, 1 degree apart, beam 0 straight ahead."""
    return SimpleNamespace(ranges=[default] * n, angle_min=angle_min,
                           angle_increment=2 * math.pi / n, range_min=0.12, range_max=3.5)


def put(s, from_deg, to_deg, r):
    """Make every beam with an angle in [from_deg, to_deg] read r."""
    for i in range(len(s.ranges)):
        a = (math.degrees(s.angle_min + i * s.angle_increment) + 180) % 360 - 180
        if from_deg <= a <= to_deg:
            s.ranges[i] = r
    return s


def known(nearest):
    return lab.SectorReport(nearest, 41, 0, 0) if nearest != math.inf else lab.SectorReport(math.inf, 0, 41, 0)


BLIND = lab.SectorReport(math.inf, 0, 0, 41)


# ---- TODO 1 -------------------------------------------------------------------
@pytest.mark.parametrize('r, kind', [(1.0, 'VALID'), (0.12, 'VALID'), (3.5, 'VALID'),
                                     (math.inf, 'NO_RETURN'), (NAN, 'INVALID'),
                                     (-math.inf, 'INVALID'), (0.01, 'INVALID'), (3.6, 'INVALID')])
def test_todo1a_classify_range(r, kind):
    assert lab.classify_range(r, 0.12, 3.5) == kind, \
        f'{r}: nan -> INVALID, +inf -> NO_RETURN, inside [range_min, range_max] -> VALID, else INVALID'


def test_todo1b_beam_angles():
    s = scan()
    assert lab.beam_angle_deg(s, 0) == pytest.approx(0.0), 'beam 0 points ahead: 0 deg'
    assert lab.beam_angle_deg(s, 90) == pytest.approx(90.0), 'beam 90 points left: +90 deg'
    assert lab.beam_angle_deg(s, 270) == pytest.approx(-90.0), \
        'beam 270 points right: fold it to -90, not 270'
    back = scan(angle_min=-math.pi)
    assert lab.beam_angle_deg(back, 180) == pytest.approx(0.0), \
        'use scan.angle_min: this scanner starts at -pi, so its beam 180 points ahead'


# ---- TODO 2 -------------------------------------------------------------------
def test_todo2a_counts_and_nearest():
    s = put(put(scan(2.0), -20, 20, 1.0), -2, 2, 0.6)
    s.ranges[0] = NAN
    rep = lab.sector_report(s, -20, 20)
    assert rep.nearest == pytest.approx(0.6), 'the nearest VALID range in the front sector is 0.6'
    assert (rep.n_valid, rep.n_no_return, rep.n_invalid) == (40, 0, 1), \
        'front sector -20..20 has 41 beams: 40 valid and the nan one invalid'


def test_todo2a_only_inside_the_sector():
    s = put(scan(2.0), 85, 95, 0.3)
    assert lab.sector_report(s, -20, 20).nearest == pytest.approx(2.0), \
        'an obstacle on the left must not appear in the front sector'
    assert lab.sector_report(s, -110, -70).nearest == pytest.approx(2.0)
    assert lab.sector_report(s, 60, 120).nearest == pytest.approx(0.3)


@pytest.mark.parametrize('value, status', [(NAN, 'UNKNOWN'), (0.01, 'UNKNOWN'),
                                           (math.inf, 'CLEAR'), (0.30, 'BLOCKED'), (2.0, 'CLEAR')])
def test_todo2b_the_review_cases(value, status):
    rep = lab.sector_report(scan(value), -20, 20)
    assert rep.status(0.5) == status, \
        f'every beam {value}: expected {status} (no evidence is NOT clear)'


def test_todo2b_half_known_is_enough():
    s = scan(1.0)
    for i in range(0, 21):           # beams 0..20 invalid: 21 of 41 -> UNKNOWN
        s.ranges[i] = NAN
    assert lab.sector_report(s, -20, 20).status(0.5) == 'UNKNOWN'
    s.ranges[20] = 1.0               # 20 of 41 invalid -> known
    assert lab.sector_report(s, -20, 20).status(0.5) == 'CLEAR'


def test_todo2b_empty_sector_is_unknown():
    assert lab.SectorReport().status(0.5) == 'UNKNOWN', 'a sector with no beams is UNKNOWN'


# ---- TODO 3 -------------------------------------------------------------------
def test_todo3a_unknown_front_stops():
    a = lab.Avoider()
    assert a.decide(BLIND, known(2.0), known(2.0)) == (0.0, 0.0)
    assert a.state == 'FORWARD', 'UNKNOWN stops the robot but keeps the state'


@pytest.mark.parametrize('front, state', [(0.49, 'TURN'), (0.50, 'FORWARD'), (0.60, 'FORWARD')])
def test_todo3b_start_turning_below_stop_dist(front, state):
    a = lab.Avoider()
    a.decide(known(front), known(2.0), known(2.0))
    assert a.state == state


def test_todo3b_hysteresis():
    a = lab.Avoider()
    a.decide(known(0.4), known(2.0), known(2.0))
    a.decide(known(0.6), known(2.0), known(2.0))
    assert a.state == 'TURN', 'between STOP_DIST and CLEAR_DIST: keep turning'
    a.decide(known(0.71), known(2.0), known(2.0))
    assert a.state == 'FORWARD', 'above CLEAR_DIST: drive again'


def test_todo3b_turn_side_chosen_once():
    a = lab.Avoider()
    v, w = a.decide(known(0.4), known(0.5), known(1.5))
    assert (v, w) == (0.0, -lab.TURN_SPEED), 'right is more open: turn right on the spot'
    v, w = a.decide(known(0.45), known(1.5), known(0.5))
    assert w == -lab.TURN_SPEED, 'the direction is chosen ONCE, when the turn starts'


def test_todo3b_unknown_side_is_not_open():
    a = lab.Avoider()
    a.decide(known(0.4), BLIND, known(0.8))
    assert a.turn_dir == -1.0, 'an UNKNOWN side must not be chosen as the open side'


def test_todo3d_speed():
    a = lab.Avoider()
    v, w = a.decide(known(math.inf), known(math.inf), known(math.inf))
    assert v == pytest.approx(lab.FORWARD_SPEED) and w == pytest.approx(0.0)
    v, _ = a.decide(known(0.85), known(2.0), known(2.0))
    assert v == pytest.approx(lab.FORWARD_SPEED * 0.5), 'halfway between STOP_DIST and SLOW_DIST: half speed'
    v, _ = a.decide(known(0.52), known(2.0), known(2.0))
    assert v == pytest.approx(lab.MIN_SPEED), 'never slower than MIN_SPEED'


def test_todo3d_steering():
    a = lab.Avoider()
    _, w = a.decide(known(2.0), known(1.5), known(0.5))
    assert w == pytest.approx(lab.SIDE_GAIN * 1.0), 'more room on the left: steer left'
    _, w = a.decide(known(2.0), known(math.inf), known(2.5))
    assert w == pytest.approx(lab.SIDE_GAIN * 1.0), 'inf counts as 3.5 m'
    _, w = a.decide(known(2.0), known(math.inf), known(0.3))
    assert w == pytest.approx(lab.TURN_SPEED), 'limit omega to TURN_SPEED'
    _, w = a.decide(known(2.0), BLIND, known(1.0))
    assert w < 0, 'an UNKNOWN side counts as 0 m: do not steer into it'
