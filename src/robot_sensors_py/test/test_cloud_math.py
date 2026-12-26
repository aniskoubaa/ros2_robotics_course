# ros2_robotics_course — test/test_cloud_math.py
# Unit tests: time of flight, PointCloud2 sizes, grouping ranges, the closest point (2i).
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
import math

from robot_sensors_py.cloud_math import (
    closest_point, cloud_bytes, group_ranges, tof_distance)


def test_tof_20ns_is_3m():
    assert math.isclose(tof_distance(20e-9), 3.0)


def test_cloud_bytes_unordered_and_depth_camera():
    assert cloud_bytes(1, 1000, 12) == (12000, 12000)
    assert cloud_bytes(480, 640, 16) == (10240, 4915200)


def test_group_ranges_lesson_trace():
    groups = group_ranges([2.0, 2.1, 2.0, 1.0, 1.1, 3.0], gap=0.5)
    assert groups == [[2.0, 2.1, 2.0], [1.0, 1.1], [3.0]]


def test_closest_point_skips_nan():
    nan = float('nan')
    point, dist = closest_point([[2.0, 0.0, 0.0], [nan, nan, nan], [0.0, 1.0, 0.0]])
    assert list(point) == [0.0, 1.0, 0.0]
    assert math.isclose(dist, 1.0)


def test_closest_point_all_invalid():
    point, dist = closest_point([[float('nan')] * 3])
    assert point is None and dist == math.inf
