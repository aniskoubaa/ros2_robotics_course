# ros2_robotics_course — test/test_pid.py
# Lesson "PID in Python, and How to Tune It", on the drone:
# P stops short, PI reaches the setpoint, D reduces the overshoot.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
from turtle_motion_py.pid import PID, DroneAltitude, G


def fly(kp, ki=0.0, kd=0.0, seconds=40.0, dt=0.01):
    pid = PID(kp, ki, kd, u_min=0.0, u_max=30.0)
    drone = DroneAltitude()
    heights = []
    for _ in range(int(seconds / dt)):
        thrust = pid.update(10.0, drone.z, dt)
        heights.append(drone.step(thrust, dt))
    return heights


def test_p_only_stops_short_by_mg_over_kp():
    final = fly(4.0)[-1]
    assert abs((10.0 - final) - G / 4.0) < 0.05     # error = m g / kp = 2.45 m


def test_pi_reaches_the_setpoint():
    assert abs(fly(4.0, 1.0)[-1] - 10.0) < 0.05


def test_d_reduces_the_overshoot():
    overshoot_pi = max(fly(4.0, 1.0)) - 10.0
    overshoot_pid = max(fly(4.0, 1.0, 3.0)) - 10.0
    assert overshoot_pid < overshoot_pi
