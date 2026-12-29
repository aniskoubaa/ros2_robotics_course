# ros2_robotics_course — bug_algorithms_py/bug_common.py
# What Bug0, Bug1 and Bug2 share: the numbers, go-to-goal and wall following.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.

"""
What Bug0, Bug1 and Bug2 share: the numbers, go-to-goal and wall following.

Course 2, module "Bug Algorithms". Pure Python, no ROS import, so every
rule is tested without a simulator.

The three algorithms differ in ONE place only, the leave rule:
    Bug0   leave as soon as the way to G is clear
    Bug1   go round the whole obstacle, then leave at the closest point Q
    Bug2   leave on the m-line, at a point closer to G than the hit point H
Everything else (drive to G, detect a hit, follow the wall) is here.
"""

import math

GOAL_TOL = 0.15      # m: close enough to the goal
HIT_DIST = 0.45      # m: front closer than this is a hit
WALL_DIST = 0.35     # m: keep the wall this far from the robot
WALL_AHEAD = 0.60    # m: while following, turn away when the front is closer
WALL_LOST = 0.80     # m: wall side farther than this: the wall is lost
KP_WALL = 1.5        # rad/s per meter of wall-distance error
LOOP_ARM = 0.50      # m: go this far from H before "back at H" counts
POINT_TOL = 0.20     # m: this close to a point is "at" the point
V_MAX, W_MAX = 0.15, 1.0

# Sectors in degrees, 0 = ahead, + = left (the same convention as the obstacle avoider).
# The side sectors reach forward to 45 degrees: a narrower one (-110..-70)
# did not see a corner coming from the front right, and the robot passed
# 1 cm from it after rounding the end of a thin wall (mini-world test).
FRONT = (-20.0, 20.0)
RIGHT = (-110.0, -45.0)
LEFT = (45.0, 110.0)

# The states. Each algorithm uses the ones it needs.
GO_TO_GOAL = 'GO_TO_GOAL'
FOLLOW_WALL = 'FOLLOW_WALL'
DONE = 'DONE'
UNREACHABLE = 'UNREACHABLE'


def wrap(angle):
    """Any angle -> -pi .. +pi."""
    return math.atan2(math.sin(angle), math.cos(angle))


def yaw_from_quaternion(x, y, z, w):
    """Rotation about z of a unit quaternion (the yaw of /odom)."""
    return math.atan2(2.0 * (w * z + x * y), 1.0 - 2.0 * (y * y + z * z))


def xy(pose):
    """Format the position of a pose for the log."""
    return f'({pose[0]:.2f}, {pose[1]:.2f})'


def clamp(value, limit):
    """Limit value to -limit .. +limit."""
    return max(-limit, min(limit, value))


def dist_to_mline(start, goal, p):
    """Distance from p to the m-line, the segment from S to G."""
    (sx, sy), (gx, gy), (px, py) = start, goal, p
    dx, dy = gx - sx, gy - sy
    t = ((px - sx) * dx + (py - sy) * dy) / (dx * dx + dy * dy)
    t = max(0.0, min(1.0, t))       # closest point of the segment
    return math.hypot(px - (sx + t * dx), py - (sy + t * dy))


def go_to_goal(pose, goal, d):
    """P-controller of lesson "Go to Goal": turn toward G, drive when roughly aimed."""
    x, y, yaw = pose
    angle_error = wrap(math.atan2(goal[1] - y, goal[0] - x) - yaw)
    omega = clamp(2.0 * angle_error, W_MAX)
    v = min(V_MAX, 1.0 * d) if abs(angle_error) < 0.5 else 0.0
    return v, omega


def follow_wall(front, right):
    """Keep the obstacle on the RIGHT at WALL_DIST (P-controller)."""
    if front.nearest < WALL_AHEAD:     # wall ahead: turn left
        return 0.0, 0.6
    if right.nearest > WALL_LOST:      # wall lost: arc right
        return 0.10, -0.2
    return 0.12, clamp(KP_WALL * (WALL_DIST - right.nearest), W_MAX)


def follow_wall_left(front, left):
    """Keep the obstacle on the LEFT: follow_wall() in a mirror (Bug1 only)."""
    if front.nearest < WALL_AHEAD:     # wall ahead: turn right
        return 0.0, -0.6
    if left.nearest > WALL_LOST:       # wall lost: arc left
        return 0.10, 0.2
    return 0.12, -clamp(KP_WALL * (WALL_DIST - left.nearest), W_MAX)


def goal_cone(pose, goal, half_width=15.0):
    """Return the sector (degrees, robot frame) that points at G (Bug0 clear test)."""
    x, y, yaw = pose
    a = math.degrees(wrap(math.atan2(goal[1] - y, goal[0] - x) - yaw))
    return max(-180.0, a - half_width), min(180.0, a + half_width)
