# ros2_robotics_course — robot_sensors_py/diff_drive.py
# Lesson "Differential Drive Kinematics":
# Differential-drive kinematics, forward, inverse, and one integration step.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
# No ROS in this file, so it can be tested with plain pytest.
# r: wheel radius (m). L: distance between the two wheels (m).
# TurtleBot3 Burger: r = 0.033 m, L = 0.160 m.
import math

BURGER_R = 0.033
BURGER_L = 0.160


def forward(w_left, w_right, r=BURGER_R, L=BURGER_L):
    """Wheel speeds (rad/s) -> robot speeds: v (m/s) and w (rad/s)."""
    v = r * (w_right + w_left) / 2.0
    w = r * (w_right - w_left) / L
    return v, w


def inverse(v, w, r=BURGER_R, L=BURGER_L):
    """Robot speeds v (m/s), w (rad/s) -> wheel speeds (rad/s), left then right."""
    w_left = (v - w * L / 2.0) / r
    w_right = (v + w * L / 2.0) / r
    return w_left, w_right


def turning_radius(v, w):
    """Distance from the robot to the center of its turn; inf when it goes straight."""
    if w == 0.0:
        return math.inf
    return abs(v / w)


def integrate(x, y, theta, v, w, dt):
    """One odometry step: move v * dt along the heading, then turn by w * dt."""
    x += v * math.cos(theta) * dt
    y += v * math.sin(theta) * dt
    theta += w * dt
    theta = math.atan2(math.sin(theta), math.cos(theta))   # keep it in [-pi, pi]
    return x, y, theta
