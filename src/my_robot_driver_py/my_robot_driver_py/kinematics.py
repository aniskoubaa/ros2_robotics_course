# ros2_robotics_course — my_robot_driver_py/kinematics.py
# The mathematics of a differential drive robot.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
# No ROS in this file, so it can be tested without a robot.
# r: wheel radius (m). L: distance between the two wheels (m). Angles in radians.
import math


def inverse(v, w, r, L):
    """Robot speeds v (m/s) and w (rad/s) -> wheel speeds (left, right) in rad/s."""
    # TODO 3
    return 0.0, 0.0                     # placeholder


def forward(left, right, r, L):
    """Wheel speeds in rad/s -> robot speeds (v, w) in m/s and rad/s."""
    # TODO 4
    return 0.0, 0.0                     # placeholder


def limit_speeds(left, right, maximum):
    """Slow down both wheels by the same factor, so that no wheel is faster than maximum."""
    # TODO 5: the robot must keep the same curve, only slower.
    return left, right                  # placeholder


def counter_difference(new, old):
    """New ticks between two values of a 16-bit counter (from -32768 to 32767)."""
    # TODO 6: after 32767 comes -32768. So from 32760 to -32766 the counter made 10 steps, not -65526.
    return new - old                    # placeholder


def integrate(x, y, theta, v, w, dt):
    """The new position (x, y, theta) after dt seconds. theta stays between -pi and +pi."""
    # TODO 7
    return x, y, theta                  # placeholder
