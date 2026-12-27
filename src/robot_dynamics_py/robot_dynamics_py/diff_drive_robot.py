# ros2_robotics_course — robot_dynamics_py/diff_drive_robot.py
# The same model for a differential drive robot: one force for each wheel.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
import math


class DiffDriveRobot:

    def __init__(self, mass=20.0, inertia=1.2, friction=10.0,
                 max_wheel_force=5.0, wheel_to_center=0.24):
        self.mass = mass                        # kg
        self.inertia = inertia                  # kg m^2, around the center
        self.friction = friction                # N for each m/s, both wheels together
        self.max_wheel_force = max_wheel_force  # N
        self.d = wheel_to_center                # m
        self.v, self.w = 0.0, 0.0               # m/s, rad/s
        self.x, self.y, self.theta = 0.0, 0.0, 0.0

    def limit(self, force):
        return max(-self.max_wheel_force, min(self.max_wheel_force, force))

    def step(self, left, right, dt):
        """Move the robot for dt seconds with the force of the left and of the right wheel."""
        left, right = self.limit(left), self.limit(right)
        force = left + right - self.friction * self.v
        torque = (right - left) * self.d - self.friction * self.d ** 2 * self.w
        self.v += force / self.mass * dt
        self.w += torque / self.inertia * dt
        self.theta += self.w * dt
        self.x += self.v * math.cos(self.theta) * dt
        self.y += self.v * math.sin(self.theta) * dt

    def forces_for(self, v, w, dt):
        """The wheel forces that give the speeds v and w after dt seconds (not limited)."""
        force = self.mass * (v - self.v) / dt + self.friction * self.v
        torque = self.inertia * (w - self.w) / dt + self.friction * self.d ** 2 * self.w
        return (force - torque / self.d) / 2.0, (force + torque / self.d) / 2.0
