# ros2_robotics_course — test/test_kalman_1d.py
# Unit tests: the worked example of the lesson, and the two limits of the gain.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
import math

from robot_sensors_py.kalman_1d import predict, update


def test_lesson_example_update():
    x, P, K = update(10.0, 0.1, 10.6, 0.3)
    assert math.isclose(K, 0.25)
    assert math.isclose(x, 10.15)
    assert math.isclose(P, 0.075)


def test_lesson_example_predict():
    x, P = predict(10.15, 0.075, 0.5, 0.02)
    assert math.isclose(x, 10.65) and math.isclose(P, 0.095)


def test_perfect_sensor_wins():
    x, P, K = update(10.0, 0.1, 10.6, 0.0)
    assert K == 1.0 and math.isclose(x, 10.6) and P == 0.0


def test_useless_sensor_is_ignored():
    x, P, K = update(10.0, 0.1, 10.6, 1e9)
    assert K < 1e-9 and math.isclose(x, 10.0, abs_tol=1e-6)


def test_update_always_shrinks_the_variance():
    _, P, _ = update(0.0, 0.5, 1.0, 0.3)
    assert P < 0.5 and P < 0.3
