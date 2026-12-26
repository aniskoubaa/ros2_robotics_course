# ros2_robotics_course — test/test_diff_drive.py
# Unit tests: forward and inverse kinematics undo each other; straight, spin and arc cases.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
import math

from robot_sensors_py.diff_drive import forward, integrate, inverse, turning_radius


def test_equal_wheels_go_straight():
    v, w = forward(5.0, 5.0)
    assert math.isclose(v, 0.165) and w == 0.0


def test_opposite_wheels_spin_in_place():
    v, w = forward(-5.0, 5.0)
    assert v == 0.0 and math.isclose(w, 2.0625)


def test_inverse_undoes_forward():
    wl, wr = inverse(0.1, 0.5)
    v, w = forward(wl, wr)
    assert math.isclose(v, 0.1) and math.isclose(w, 0.5)


def test_burger_example_wheel_speeds():
    wl, wr = inverse(0.1, 0.5)
    assert math.isclose(wl, 1.8182, abs_tol=1e-4)
    assert math.isclose(wr, 4.2424, abs_tol=1e-4)


def test_turning_radius():
    assert math.isclose(turning_radius(0.1, 0.5), 0.2)
    assert turning_radius(0.2, 0.0) == math.inf


def test_quarter_circle_ends_near_the_corner():
    x, y, th = 0.0, 0.0, 0.0
    dt = 0.001
    for _ in range(int((math.pi / 2) / 0.5 / dt)):
        x, y, th = integrate(x, y, th, 0.1, 0.5, dt)
    assert math.isclose(x, 0.2, abs_tol=1e-3) and math.isclose(y, 0.2, abs_tol=1e-3)
