# ros2_robotics_course — diff_drive_driver_py/wheels.py
# Small math of a wheel with an encoder and a gear: ticks, angles, and the speed limit.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
# No ROS in this file, so it can be tested with plain pytest.
import math


def ticks_per_wheel_turn(ticks_per_motor_turn, gear_ratio):
    """The motor turns gear_ratio times when the wheel turns one time."""
    return ticks_per_motor_turn * gear_ratio


def ticks_to_angle(ticks, ticks_per_turn):
    """Encoder ticks -> the angle of the wheel, in radians."""
    return 2.0 * math.pi * ticks / ticks_per_turn


def limit_speeds(left, right, max_speed):
    """Slow down both wheels by the same factor, so the robot keeps its path."""
    fastest = max(abs(left), abs(right))
    if fastest <= max_speed:
        return left, right
    factor = max_speed / fastest
    return left * factor, right * factor
