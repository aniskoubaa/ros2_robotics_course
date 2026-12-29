# ros2_robotics_course — bug_algorithms_py/bug1_logic.py
# Bug1: go round the whole obstacle, then leave at the point closest to G.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.

"""
Bug1: go round the whole obstacle, then leave at the point closest to G.

Course 2, lesson "Bug1: Go Around Once, Then Leave".

    GO_TO_GOAL  -> FOLLOW_WALL   aimed at G and front nearest < HIT_DIST   (hit H)
    FOLLOW_WALL                  one full lap, wall on the right. Remember Q,
                                 the point of the lap closest to G, and how far
                                 along the lap it was.
    FOLLOW_WALL -> TURN_AROUND   back at H, and Q is nearer going back
    FOLLOW_WALL -> GO_TO_Q       back at H, and Q is nearer going on
    TURN_AROUND -> GO_TO_Q       turned 180 degrees: follow with the wall on the left
    GO_TO_Q     -> GO_TO_GOAL    at Q (leave point L)
    GO_TO_GOAL  -> UNREACHABLE   a new hit right at Q: G cannot be reached
    any         -> DONE          d < GOAL_TOL

Going back the shorter way gives the bound of the lesson: at most 1.5 laps.
"""

import math

from bug_algorithms_py.bug_common import (
    DONE, FOLLOW_WALL, follow_wall, follow_wall_left, GO_TO_GOAL, go_to_goal,
    GOAL_TOL, HIT_DIST, LOOP_ARM, POINT_TOL, UNREACHABLE, WALL_DIST, wrap, xy)
from reactive_nav_py.scan_sectors import UNKNOWN

TURN_AROUND = 'TURN_AROUND'
GO_TO_Q = 'GO_TO_Q'


class Bug1:
    """The Bug1 state machine. Call step() once per scan."""

    name = 'Bug1'

    def __init__(self, goal):
        self.goal = goal
        self.start = None
        self.state = GO_TO_GOAL
        self.hit = None           # H
        self.armed = False
        self.lap = 0.0            # meters driven along the wall since H
        self.last = None          # previous position, to add up self.lap
        self.q, self.q_dist, self.q_lap = None, math.inf, 0.0   # Q, |QG|, lap at Q
        self.wall_on_left = False
        self.turn_target = 0.0
        self.hits, self.leaves = [], []   # for the RViz markers

    def step(self, pose, front, right, left):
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
            return 0.0, 0.0, f'UNKNOWN: front {front.describe()} -> stop'
        if self.state == GO_TO_GOAL:
            return self.drive_to_goal(pose, d, front)
        if self.state == TURN_AROUND:
            error = wrap(self.turn_target - pose[2])
            if abs(error) > 0.15:
                return 0.0, 0.6 if error > 0 else -0.6, 'TURN_AROUND: Q is nearer going back'
            self.state = GO_TO_Q
        return self.follow(pose, d, front, right, left)

    def drive_to_goal(self, pose, d, front):
        """GO_TO_GOAL: drive to G, and start a lap at a hit point."""
        v, omega = go_to_goal(pose, self.goal, d)
        if v == 0.0 or front.nearest >= HIT_DIST:
            return v, omega, f'GO_TO_GOAL: {d:.2f} m from G'
        if self.q is not None and math.dist(pose[:2], self.q) < LOOP_ARM:
            self.state = UNREACHABLE        # left at Q and blocked at once
            return 0.0, 0.0, 'UNREACHABLE: blocked again at Q -> stop'
        self.state = FOLLOW_WALL            # hit point H: a new lap
        self.hit, self.armed = pose[:2], False
        self.hits.append(self.hit)
        self.lap, self.last = 0.0, pose[:2]
        self.q, self.q_dist, self.q_lap = pose[:2], d, 0.0
        self.wall_on_left = False
        return 0.0, 0.6, f'HIT: H = {xy(pose)}, {d:.2f} m from G'

    def follow(self, pose, d, front, right, left):
        """FOLLOW_WALL (the lap) and GO_TO_Q (the way back to Q)."""
        self.lap += math.dist(pose[:2], self.last)
        self.last = pose[:2]
        if self.state == FOLLOW_WALL:
            if d < self.q_dist:                     # a new closest point
                self.q, self.q_dist, self.q_lap = pose[:2], d, self.lap
            from_h = math.dist(pose[:2], self.hit)
            self.armed = self.armed or from_h > LOOP_ARM
            if self.armed and from_h < POINT_TOL:   # one lap done
                if self.q_lap <= self.lap / 2.0:    # Q is nearer going on
                    self.state = GO_TO_Q
                    return 0.0, 0.0, f'LAP: {self.lap:.1f} m, Q = {xy(self.q)}, going on'
                self.state = TURN_AROUND            # Q is nearer going back
                self.wall_on_left = True
                self.turn_target = wrap(pose[2] + math.pi)
                return 0.0, 0.0, f'LAP: {self.lap:.1f} m, Q = {xy(self.q)}, going back'
        elif math.dist(pose[:2], self.q) < POINT_TOL:  # GO_TO_Q: arrived
            self.state = GO_TO_GOAL                 # leave point L = Q
            self.leaves.append(pose[:2])
            return 0.0, 0.0, f'LEAVE: L = Q = {xy(pose)}, {d:.2f} m from G'
        side = left if self.wall_on_left else right
        if side.status(WALL_DIST) == UNKNOWN:
            return 0.0, 0.0, f'UNKNOWN: wall side {side.describe()} -> stop'
        if self.wall_on_left:
            v, omega = follow_wall_left(front, left)
        else:
            v, omega = follow_wall(front, right)
        label = 'FOLLOW_WALL' if self.state == FOLLOW_WALL else 'GO_TO_Q'
        return v, omega, f'{label}: wall {side.nearest:.2f} m'
