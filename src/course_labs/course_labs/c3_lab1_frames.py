# ros2_robotics_course — course_labs/c3_lab1_frames.py
# Course 3, Lab 1: frame arithmetic for the obstacle locator (YOU write TODO 1-5).
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
# Pure Python, no ROS. Test your work without the simulator:
#     ./course check c3_lab1
# Each function is 1 to 10 lines. The lab sheet is labs/c3_lab1_tf2_and_urdf.md.
import math


# ---- TODO 1 -----------------------------------------------------------------
def yaw_to_quaternion(yaw):
    """Return the quaternion (x, y, z, w) of a rotation of `yaw` radians about z."""
    # TODO 1: a rotation about z only has x = y = 0, z = sin(yaw/2), w = cos(yaw/2).
    raise NotImplementedError('TODO 1: yaw_to_quaternion')


# ---- TODO 2 -----------------------------------------------------------------
def quaternion_to_yaw(x, y, z, w):
    """Return the yaw (rotation about z, radians) of the quaternion (x, y, z, w)."""
    # TODO 2: yaw = atan2(2 (w z + x y), 1 - 2 (y^2 + z^2)). Use math.atan2.
    raise NotImplementedError('TODO 2: quaternion_to_yaw')


# ---- TODO 3 -----------------------------------------------------------------
def beam_to_point(distance, angle):
    """Return (x, y) of a laser beam: `distance` metres at `angle` radians from x."""
    # TODO 3: polar -> Cartesian. x = distance cos(angle), y = distance sin(angle).
    raise NotImplementedError('TODO 3: beam_to_point')


# ---- TODO 4 -----------------------------------------------------------------
def transform_point_2d(point, translation, yaw):
    """
    Express a point of the child frame in the parent frame.

    translation (tx, ty) and yaw are the pose of the child frame in the parent
    frame. First rotate the point by yaw, then add the translation.
    """
    # TODO 4: x' = cos(yaw) x - sin(yaw) y + tx
    #         y' = sin(yaw) x + cos(yaw) y + ty
    raise NotImplementedError('TODO 4: transform_point_2d')


# ---- TODO 5 -----------------------------------------------------------------
def closest_valid_beam(ranges, angle_min, angle_increment, range_min, range_max):
    """
    Return (distance, angle) of the shortest VALID beam, or None.

    A beam is valid when it is a finite number between range_min and range_max.
    NaN, inf and out-of-range values are not obstacles and are skipped. If no
    beam is valid the answer is None: "I do not know", not "the way is clear".
    """
    # TODO 5: loop over ranges with enumerate(). The angle of beam i is
    #         angle_min + i * angle_increment. Skip a beam when
    #         not math.isfinite(r) or r < range_min or r > range_max.
    #         Keep the shortest one. Return None when no beam is valid.
    raise NotImplementedError('TODO 5: closest_valid_beam')
