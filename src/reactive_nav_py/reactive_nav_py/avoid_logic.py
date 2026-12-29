# ros2_robotics_course — reactive_nav_py/avoid_logic.py
# The obstacle avoider's decision: two states, two thresholds, one safety gate.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.

"""
The obstacle avoider's decision: two states, two thresholds, one safety gate.

Course 2, lesson "Obstacle Avoidance on TurtleBot3". Pure Python: one scan's sector reports in, one
(v, omega) command out, plus the reason, so the rule is tested headless.

    FORWARD -> TURN      front nearest < STOP_DIST    (side chosen once)
    TURN    -> FORWARD   front nearest > CLEAR_DIST
    front UNKNOWN        v = 0, omega = 0, state kept (no evidence: no motion)

Between STOP_DIST and CLEAR_DIST the state is kept (hysteresis), so the
robot does not switch on every scan near one threshold.
"""

import math

from reactive_nav_py.scan_sectors import UNKNOWN

STOP_DIST = 0.50      # m: closer ahead -> start turning
CLEAR_DIST = 0.70     # m: farther ahead -> drive again
FORWARD_SPEED = 0.15  # m/s (burger maximum: 0.22)
TURN_SPEED = 0.8      # rad/s

FRONT = (-20.0, 20.0)   # degrees, 0 = ahead, + = left
LEFT = (20.0, 60.0)
RIGHT = (-60.0, -20.0)

FORWARD = 'FORWARD'
TURN = 'TURN'


def side_score(report):
    """How open a side is: its nearest valid range, or -1 when unknown."""
    if not report.known:
        return -1.0
    return report.nearest


class Avoider:
    """The state of the avoider and its rule. step() is called once per scan."""

    def __init__(self):
        self.state = FORWARD
        self.turn_dir = 1.0          # +1 left, -1 right; fixed for one turn

    def step(self, front, left, right):
        """Return (v, omega, reason) for one scan's three SectorReports."""
        if front.status(STOP_DIST) == UNKNOWN:
            why = f'UNKNOWN: front {front.describe()} -> stop'
            return 0.0, 0.0, why
        if self.state == FORWARD and front.nearest < STOP_DIST:
            self.state = TURN
            more_left = side_score(left) >= side_score(right)
            self.turn_dir = 1.0 if more_left else -1.0
        elif self.state == TURN and front.nearest > CLEAR_DIST:
            self.state = FORWARD
        if self.state == TURN:
            side = 'left' if self.turn_dir > 0 else 'right'
            reason = f'TURN: front {_fmt(front.nearest)} m, turning {side}'
            return 0.0, self.turn_dir * TURN_SPEED, reason
        reason = f'FORWARD: front {_fmt(front.nearest)} m'
        return FORWARD_SPEED, 0.0, reason


def _fmt(r):
    return 'inf' if r == math.inf else f'{r:.2f}'
