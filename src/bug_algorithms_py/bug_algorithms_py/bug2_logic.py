# ros2_robotics_course — bug_algorithms_py/bug2_logic.py
# Bug2 as a state machine, with the avoider's sensing rules. Pure Python.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.

"""
Bug2 as a state machine, with the avoider's sensing rules. Pure Python.

Course 2, lesson "Bug2: Follow the Line to the Goal". Adapted from EE 414 simple_bug2.py.

    GO_TO_GOAL  -> FOLLOW_WALL   aimed at G and front nearest < HIT_DIST   (hit H)
    FOLLOW_WALL -> GO_TO_GOAL    on the m-line and d < |HG| - 0.10   (leave point L)
    FOLLOW_WALL -> UNREACHABLE   back at H (within 0.20 m) with no leave point
    any         -> DONE          d < GOAL_TOL
    front or right sector UNKNOWN (mostly invalid beams) -> stop, state kept

Both FOLLOW_WALL exits count only after the robot has been more than 0.5 m
from H (armed): turning on the spot at H is not a lap. A hit counts only
while the robot drives toward G; turning on the spot toward G cannot hit.

step() takes the pose (x, y, yaw) and two SectorReports and returns
(v, omega, reason). reason starts with a label (GO_TO_GOAL, HIT, FOLLOW_WALL,
LEAVE, DONE, UNREACHABLE, UNKNOWN) so the node can log label changes.
"""

import math

from bug_algorithms_py.bug_common import (
    dist_to_mline, DONE, FOLLOW_WALL, follow_wall, GO_TO_GOAL, go_to_goal,
    GOAL_TOL, HIT_DIST, LOOP_ARM, POINT_TOL, UNREACHABLE, WALL_DIST, xy)
from reactive_nav_py.scan_sectors import UNKNOWN

MLINE_TOL = 0.08     # m: this close to the m-line is "on it"
LEAVE_MARGIN = 0.10  # m: a leave point must be this much closer than H


class Bug2:
    """The Bug2 state machine. Call step() once per scan."""

    name = 'Bug2'

    def __init__(self, goal):
        self.goal = goal
        self.start = None         # S: the first pose
        self.state = GO_TO_GOAL
        self.hit = None           # H
        self.hit_dist = 0.0       # |HG|
        self.armed = False        # True once the robot is LOOP_ARM away from H
        self.hits, self.leaves = [], []   # every H and L, for the RViz markers

    def step(self, pose, front, right):
        """Return (v, omega, reason) for one scan."""
        if self.state in (DONE, UNREACHABLE):
            return 0.0, 0.0, f'{self.state}: stopped'
        if self.start is None:
            self.start = pose[:2]
        d = math.dist(pose[:2], self.goal)
        if d < GOAL_TOL:
            self.state = DONE
            return 0.0, 0.0, f'DONE: goal reached, {d:.2f} m from G'
        if front.status(HIT_DIST) == UNKNOWN:
            why = f'UNKNOWN: front {front.describe()} -> stop'
            return 0.0, 0.0, why
        reason = None
        if self.state == GO_TO_GOAL:
            v, omega = go_to_goal(pose, self.goal, d)
            # turning on the spot cannot hit; driving can
            if v == 0.0 or front.nearest >= HIT_DIST:
                return v, omega, f'GO_TO_GOAL: {d:.2f} m from G'
            self.state = FOLLOW_WALL                # hit point H
            self.hit, self.hit_dist = pose[:2], d
            self.hits.append(self.hit)
            self.armed = False
            reason = f'HIT: H = {xy(pose)}, |HG| = {d:.2f} m'
        return self.follow(pose, d, front, right, reason)

    def follow(self, pose, d, front, right, reason):
        """FOLLOW_WALL: leave, give up, or follow the wall one more step."""
        from_h = math.dist(pose[:2], self.hit)
        self.armed = self.armed or from_h > LOOP_ARM
        line_d = dist_to_mline(self.start, self.goal, pose[:2])
        closer = d < self.hit_dist - LEAVE_MARGIN
        if self.armed and line_d < MLINE_TOL and closer:
            self.state = GO_TO_GOAL                 # leave point L
            self.leaves.append(pose[:2])
            why = f'LEAVE: L = {xy(pose)}, {d:.2f} m from G'
            return 0.0, 0.0, why
        if self.armed and from_h < POINT_TOL:
            self.state = UNREACHABLE                # a loop, no L
            why = 'UNREACHABLE: back at H, no leave point -> stop'
            return 0.0, 0.0, why
        if right.status(WALL_DIST) == UNKNOWN:
            why = f'UNKNOWN: right {right.describe()} -> stop'
            return 0.0, 0.0, why
        v, omega = follow_wall(front, right)
        if reason is None:
            reason = f'FOLLOW_WALL: right {right.nearest:.2f} m'
        return v, omega, reason
