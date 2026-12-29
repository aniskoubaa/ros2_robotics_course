# ros2_robotics_course — robot_sensors_py/cloud_math.py
# Lesson "LiDAR and Point Clouds":
# LiDAR time of flight, PointCloud2 sizes, grouping scan points, the closest point.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
import math

import numpy as np

LIGHT_SPEED = 3.0e8   # m/s


def tof_distance(t):
    """Distance from the round-trip time t (s) of a laser pulse: d = c t / 2."""
    return LIGHT_SPEED * t / 2.0


def cloud_bytes(height, width, point_step):
    """row_step and the size of data for a PointCloud2."""
    row_step = point_step * width
    return row_step, row_step * height


def group_ranges(ranges, gap=0.5):
    """Split neighboring ranges into groups: a jump bigger than gap starts a new one."""
    groups = [[ranges[0]]]
    for r in ranges[1:]:
        if abs(r - groups[-1][-1]) > gap:
            groups.append([r])
        else:
            groups[-1].append(r)
    return groups


def closest_point(xyz):
    """Closest valid point of an N x 3 array and its distance; NaN rows are skipped."""
    xyz = np.asarray(xyz, dtype=np.float64).reshape(-1, 3)
    valid = xyz[np.isfinite(xyz).all(axis=1)]
    if len(valid) == 0:
        return None, math.inf
    dist = np.linalg.norm(valid, axis=1)
    k = int(np.argmin(dist))
    return valid[k], float(dist[k])
