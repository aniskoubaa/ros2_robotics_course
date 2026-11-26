# ros2_robotics_course — tf2_examples_py/test/test_frames.py
# The numbers of lessons 1a and 1c, computed by frames.py.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
import math

import pytest

from tf2_examples_py import frames


def close(a, b, tol=1e-6):
    return all(abs(x - y) < tol for x, y in zip(a, b))


def test_lesson_1a_worked_example():
    # Robot at (2, 1) in map, yaw 90 deg; point (1.5, 0.5) in base_link.
    p = frames.transform_point_2d((1.5, 0.5), (2.0, 1.0), math.radians(90))
    assert close(p, (1.5, 2.5))


def test_rotate_then_translate_order_matters():
    rx, ry = frames.rotate_2d(1.5 + 2.0, 0.5 + 1.0, math.radians(90))
    assert not close((rx, ry), (1.5, 2.5), 1e-3)


def test_yaw_90_is_0707():
    q = frames.yaw_to_quaternion(math.radians(90))
    assert round(q[2], 3) == 0.707 and round(q[3], 3) == 0.707


@pytest.mark.parametrize('deg', [-179.0, -90.0, 0.0, 45.0, 135.0, 179.0])
def test_yaw_round_trip(deg):
    q = frames.yaw_to_quaternion(math.radians(deg))
    assert math.degrees(frames.quaternion_to_yaw(*q)) == pytest.approx(deg)


def test_static_transform_publisher_numbers():
    # Lesson 1c: roll 0.5, pitch 0.4, yaw 0.2 prints (0.222044, 0.215738, 0.045896, 0.949762).
    q = frames.rpy_to_quaternion(0.5, 0.4, 0.2)
    assert close(q, (0.222044, 0.215738, 0.045896, 0.949762))


def test_matches_tf_transformations():
    tf = pytest.importorskip('tf_transformations')
    for rpy in [(0.5, 0.4, 0.2), (math.radians(30), math.radians(42), math.radians(58))]:
        assert close(frames.rpy_to_quaternion(*rpy), tf.quaternion_from_euler(*rpy))
