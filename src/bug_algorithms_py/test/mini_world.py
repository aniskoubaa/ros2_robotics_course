# ros2_robotics_course — bug_algorithms_py/test/mini_world.py
# Test tool, not course material: a 2D world for the pure Bug logic.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.

"""
Test tool, not course material: a 2D world for the pure Bug logic.

Kinematic differential drive, 360-beam raycast lidar with TurtleBot3 LDS-01
geometry (range 0.12-3.5 m, +inf beyond range, beams 37 and 38 always nan),
5 scans per second, exact pose. No inertia, no slip: it checks the rules,
not Gazebo physics.
"""

import math
import struct
from types import SimpleNamespace

from bug_algorithms_py.bug0_logic import Bug0
from bug_algorithms_py.bug1_logic import Bug1
from bug_algorithms_py.bug2_logic import Bug2
from bug_algorithms_py.bug_common import FRONT, goal_cone, LEFT, RIGHT
from reactive_nav_py.scan_sectors import scan_sector

ROBOT_RADIUS = 0.105
N_BEAMS = 360
NAN_BEAMS = (37, 38)


def box(x0, y0, x1, y1):
    return [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)),
            ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]


def ray(px, py, a, walls):
    dx, dy = math.cos(a), math.sin(a)
    best = math.inf
    for (x1, y1), (x2, y2) in walls:
        ex, ey = x2 - x1, y2 - y1
        den = dx * ey - dy * ex
        if abs(den) < 1e-12:
            continue
        t = ((x1 - px) * ey - (y1 - py) * ex) / den
        u = ((x1 - px) * dy - (y1 - py) * dx) / den
        if t > 0 and 0 <= u <= 1:
            best = min(best, t)
    return best


def clearance(px, py, walls):
    best = math.inf
    for (x1, y1), (x2, y2) in walls:
        ex, ey = x2 - x1, y2 - y1
        t = max(0.0, min(1.0, ((px - x1) * ex + (py - y1) * ey) / (ex * ex + ey * ey)))
        best = min(best, math.hypot(px - x1 - t * ex, py - y1 - t * ey))
    return best - ROBOT_RADIUS


def scan_at(x, y, yaw, walls):
    # Same beam step as the TurtleBot3 LDS-01 in Gazebo: 6.28 / 359 rad, stored
    # as float32 in sensor_msgs/LaserScan (40 front beams, 65 right beams).
    inc = struct.unpack('f', struct.pack('f', 6.28 / (N_BEAMS - 1)))[0]
    ranges = []
    for i in range(N_BEAMS):
        r = ray(x, y, yaw + i * inc, walls)
        ranges.append(float('nan') if i in NAN_BEAMS else (r if r <= 3.5 else math.inf))
    return SimpleNamespace(ranges=ranges, angle_min=0.0, angle_increment=inc,
                           range_min=0.12, range_max=3.5)


def cup():
    """Return the walls of the cup, open toward S, inside an arena: S = (0, 0), G = (5, 0)."""
    return (box(-2.0, -3.0, 7.0, 3.0)
            + [((1.0, 1.0), (1.0, 1.5)), ((1.0, 1.5), (3.5, 1.5)),
               ((3.5, 1.5), (3.5, -1.5)), ((3.5, -1.5), (1.0, -1.5)),
               ((1.0, -1.5), (1.0, -1.0)), ((1.0, -1.0), (3.0, -1.0)),
               ((3.0, -1.0), (3.0, 1.0)), ((3.0, 1.0), (1.0, 1.0))])


def run_bug(algorithm, walls, start, goal, max_time=400.0):
    """Drive one Bug in the world. Returns (final state, labelled events, stats)."""
    x, y, yaw = start
    bug = {'bug0': Bug0, 'bug1': Bug1, 'bug2': Bug2}[algorithm](goal)
    events, last_label = [], None
    min_clear, path, t = math.inf, 0.0, 0.0
    while t < max_time:
        scan = scan_at(x, y, yaw, walls)
        pose = (x, y, yaw)
        front, right = scan_sector(scan, *FRONT), scan_sector(scan, *RIGHT)
        if algorithm == 'bug0':
            v, w, reason = bug.step(pose, front, right,
                                    scan_sector(scan, *goal_cone(pose, goal)))
        elif algorithm == 'bug1':
            v, w, reason = bug.step(pose, front, right, scan_sector(scan, *LEFT))
        else:
            v, w, reason = bug.step(pose, front, right)
        label = reason.split(':')[0]
        if label != last_label:
            events.append(reason)
            last_label = label
        if bug.state in ('DONE', 'UNREACHABLE'):
            break
        for _ in range(10):                      # 0.2 s between scans
            nx, ny = x + v * math.cos(yaw) * 0.02, y + v * math.sin(yaw) * 0.02
            path += math.hypot(nx - x, ny - y)
            x, y = nx, ny
            yaw = math.atan2(math.sin(yaw + w * 0.02), math.cos(yaw + w * 0.02))
            min_clear = min(min_clear, clearance(x, y, walls))
        t += 0.2
    return bug.state, events, {'time': t, 'path': path, 'min_clearance': min_clear,
                               'final': (x, y), 'hits': len(bug.hits)}


def run_bug2(walls, start, goal, max_time=400.0):
    """Bug2 only (the older tests)."""
    return run_bug('bug2', walls, start, goal, max_time)
