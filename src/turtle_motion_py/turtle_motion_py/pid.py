# ros2_robotics_course — turtle_motion_py/pid.py
# Module "Feedback and PID Control":
# The drone-altitude plant (its dynamics) and a PID controller, without ROS.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   u = kp * e  +  ki * (sum of e * dt)  +  kd * (change of e) / dt      e = setpoint - y
G = 9.81   # gravity, m/s^2


class PID:
    """P reacts to the error, I removes the remaining error, D damps the swings."""

    def __init__(self, kp, ki=0.0, kd=0.0, u_min=None, u_max=None, i_limit=50.0):
        self.kp = kp
        self.ki = ki
        self.kd = kd
        self.u_min = u_min
        self.u_max = u_max
        self.i_limit = i_limit          # anti-windup: the integral cannot grow forever
        self.integral = 0.0
        self.previous_error = None

    def update(self, setpoint, measurement, dt):
        error = setpoint - measurement
        # I: add up the error over time (clamped)
        self.integral += error * dt
        self.integral = max(-self.i_limit, min(self.i_limit, self.integral))
        # D: how fast the error changes (zero on the first call: no history yet)
        if self.previous_error is None:
            derivative = 0.0
        else:
            derivative = (error - self.previous_error) / dt
        self.previous_error = error

        u = self.kp * error + self.ki * self.integral + self.kd * derivative
        # the actuator has limits: a motor cannot give more than u_max
        if self.u_max is not None:
            u = min(u, self.u_max)
        if self.u_min is not None:
            u = max(u, self.u_min)
        return u


class DroneAltitude:
    """A drone that can only move up and down.

    mass * acceleration = thrust - mass * g - drag * velocity
    The motors need a constant thrust (mass * g) just to hover.
    """

    def __init__(self, mass=1.0, drag=1.0, max_thrust=30.0):
        self.mass = mass
        self.drag = drag
        self.max_thrust = max_thrust
        self.z = 0.0      # altitude, m
        self.vz = 0.0     # vertical speed, m/s

    def step(self, thrust, dt):
        thrust = max(0.0, min(self.max_thrust, thrust))
        acceleration = (thrust - self.mass * G - self.drag * self.vz) / self.mass
        self.vz += acceleration * dt
        self.z += self.vz * dt
        if self.z < 0.0:                  # on the ground: it cannot sink further
            self.z = 0.0
            self.vz = max(0.0, self.vz)
        return self.z
