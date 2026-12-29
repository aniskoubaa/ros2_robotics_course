# ros2_robotics_course — bug_algorithms_py/bug0_logic.py
# Bug0: leave the wall as soon as the way to the goal is clear. Pure Python.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.

"""
Bug0: leave the wall as soon as the way to the goal is clear. Pure Python.

Course 2, lesson "Bug0, and Why It Can Loop".

    GO_TO_GOAL  -> FOLLOW_WALL   aimed at G and front nearest < HIT_DIST   (hit H)
    FOLLOW_WALL -> GO_TO_GOAL    the cone toward G is clear for CLEAR_AHEAD m (or up to G)
    any         -> DONE          d < GOAL_TOL

Bug0 has NO memory: no m-line, no record of H. It decides from the current
scan only. That is why it can loop for ever in a cup:
at the opening the way to G looks clear, so it drives back into the cup.
This node does not detect that loop. Bug0 cannot: it remembers nothing.
"""

import math

from bug_algorithms_py.bug_common import (
    DONE, FOLLOW_WALL, follow_wall, GO_TO_GOAL, go_to_goal, GOAL_TOL,
    HIT_DIST, LOOP_ARM, WALL_DIST, xy)
from reactive_nav_py.scan_sectors import CLEAR, UNKNOWN

CLEAR_AHEAD = 2.0    # m: the cone toward G must be free this far (or up to G) to leave


class Bug0:
    """The Bug0 state machine. Call step() once per scan."""

    name = 'Bug0'

    def __init__(self, goal):
        self.goal = goal
        self.start = None
        self.state = GO_TO_GOAL
        self.hit = None           # only to wait until the robot has moved on
        self.hits, self.leaves = [], []   # for the RViz markers only

    def step(self, pose, front, right, cone):
        """Return (v, omega, reason). cone = the sector that points at G."""
        if self.state == DONE:
            return 0.0, 0.0, 'DONE: stopped'
        if self.start is None:
            self.start = pose[:2]
        d = math.dist(pose[:2], self.goal)
        if d < GOAL_TOL:
            self.state = DONE
            return 0.0, 0.0, f'DONE: goal reached, {d:.2f} m from G'
        if front.status(HIT_DIST) == UNKNOWN:
            return 0.0, 0.0, f'UNKNOWN: front {front.describe()} -> stop'
        if self.state == GO_TO_GOAL:
            v, omega = go_to_goal(pose, self.goal, d)
            if v == 0.0 or front.nearest >= HIT_DIST:
                return v, omega, f'GO_TO_GOAL: {d:.2f} m from G'
            self.state = FOLLOW_WALL                # hit point H
            self.hit = pose[:2]
            self.hits.append(self.hit)
            return 0.0, 0.6, f'HIT: H = {xy(pose)}, {d:.2f} m from G'
        # FOLLOW_WALL: the Bug0 leave rule
        moved_on = math.dist(pose[:2], self.hit) > LOOP_ARM
        if moved_on and cone.status(min(CLEAR_AHEAD, d)) == CLEAR:
            self.state = GO_TO_GOAL                 # leave point L
            self.leaves.append(pose[:2])
            return 0.0, 0.0, f'LEAVE: L = {xy(pose)}, way to G is clear'
        if right.status(WALL_DIST) == UNKNOWN:
            return 0.0, 0.0, f'UNKNOWN: right {right.describe()} -> stop'
        v, omega = follow_wall(front, right)
        return v, omega, f'FOLLOW_WALL: right {right.nearest:.2f} m'
