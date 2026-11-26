# ros2_robotics_course — tf2_examples_py/frames.py
# Frame arithmetic by hand: the formulas of lessons 1a and 1c, no ROS needed.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
"""
Frame arithmetic by hand.

Lesson 1a, one point in two frames:
    p_parent = R(theta) * p_child + t
    robot at t = (2, 1), theta = 90 deg, point (1.5, 0.5) in base_link
    ->  the same point is (1.5, 2.5) in map

Lesson 1c, a rotation about z only (yaw):
    q = (0, 0, sin(yaw/2), cos(yaw/2))     and back:  yaw = 2 * atan2(z, w)

Quaternions are written (x, y, z, w), the order ROS uses.
"""

import math


def rotate_2d(x, y, theta):
    """Rotate the vector (x, y) by theta radians, counter-clockwise."""
    c = math.cos(theta)
    s = math.sin(theta)
    return (c * x - s * y, s * x + c * y)


def transform_point_2d(point, translation, theta):
    """
    Express a point of the child frame in the parent frame.

    translation and theta are the pose of the child frame in the parent frame
    (what `tf2_echo parent child` prints). First rotate, then translate.
    """
    rx, ry = rotate_2d(point[0], point[1], theta)
    return (rx + translation[0], ry + translation[1])


def yaw_to_quaternion(yaw):
    """Return the quaternion (x, y, z, w) of a rotation about z."""
    return (0.0, 0.0, math.sin(yaw / 2.0), math.cos(yaw / 2.0))


def quaternion_to_yaw(x, y, z, w):
    """Return the yaw (rotation about z) of a quaternion, in radians."""
    return math.atan2(2.0 * (w * z + x * y), 1.0 - 2.0 * (y * y + z * z))


def rpy_to_quaternion(roll, pitch, yaw):
    """Return (x, y, z, w) for roll, pitch and yaw in radians."""
    cr, sr = math.cos(roll / 2.0), math.sin(roll / 2.0)
    cp, sp = math.cos(pitch / 2.0), math.sin(pitch / 2.0)
    cy, sy = math.cos(yaw / 2.0), math.sin(yaw / 2.0)
    return (
        sr * cp * cy - cr * sp * sy,
        cr * sp * cy + sr * cp * sy,
        cr * cp * sy - sr * sp * cy,
        cr * cp * cy + sr * sp * sy,
    )
