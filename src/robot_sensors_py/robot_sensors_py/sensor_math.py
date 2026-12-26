# ros2_robotics_course — robot_sensors_py/sensor_math.py
# The small math of modules 2 and 3: quaternion to yaw, and the closest valid range in a sector.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
# No ROS in this file, so it can be tested with plain pytest.
import math


def yaw_from_quaternion(x, y, z, w):
    """Heading (rotation around z) of a quaternion, in radians, in [-pi, pi]."""
    siny_cosp = 2.0 * (w * z + x * y)
    cosy_cosp = 1.0 - 2.0 * (y * y + z * z)
    return math.atan2(siny_cosp, cosy_cosp)


def is_valid_range(r, range_min, range_max):
    """A beam is valid only if it is a number inside [range_min, range_max].

    NaN, inf, and values outside the limits carry no distance: we drop them.
    """
    return math.isfinite(r) and range_min <= r <= range_max


def sector_beams(ranges, angle_min, angle_increment, from_deg, to_deg):
    """The ranges whose beam angle is between from_deg and to_deg (0 = straight ahead).

    A sector that crosses the back of the robot is written from > to,
    for example (165, -165) for "behind".
    """
    beams = []
    for i, r in enumerate(ranges):
        angle = math.degrees(angle_min + i * angle_increment)
        angle = (angle + 180.0) % 360.0 - 180.0         # into [-180, 180)
        if from_deg <= to_deg:
            inside = from_deg <= angle <= to_deg
        else:
            inside = angle >= from_deg or angle <= to_deg
        if inside:
            beams.append(r)
    return beams


def sector_min(ranges, angle_min, angle_increment, range_min, range_max,
               from_deg, to_deg):
    """Closest VALID range in a sector, or None when no beam is valid.

    None means no valid distance: the caller decides. sector_text tells
    "clear" (only +inf) from "unknown" (only NaN or out-of-limit values).
    """
    beams = sector_beams(ranges, angle_min, angle_increment, from_deg, to_deg)
    valid = [r for r in beams if is_valid_range(r, range_min, range_max)]
    if not valid:
        return None
    return min(valid)


def sector_text(ranges, angle_min, angle_increment, range_min, range_max,
                from_deg, to_deg):
    """Describe a sector in words, keeping three cases apart.

    '0.85 m'     the closest valid beam
    'clear'      no valid beam, but beams report +inf: by the LaserScan
                 convention (REP 117) +inf means "no object within range_max"
    'unknown'    only NaN or out-of-limit values: we know nothing
    """
    d = sector_min(ranges, angle_min, angle_increment, range_min, range_max,
                   from_deg, to_deg)
    if d is not None:
        return f'{d:.2f} m'
    beams = sector_beams(ranges, angle_min, angle_increment, from_deg, to_deg)
    if any(r == math.inf for r in beams):
        return f'clear (> {range_max:.1f} m)'
    return 'unknown'
