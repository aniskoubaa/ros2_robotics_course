# ros2_robotics_course — robot_dynamics_py/straight_robot.py
# The dynamic model of a robot that drives straight: force -> acceleration -> speed -> position.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.


class StraightRobot:

    def __init__(self, mass=20.0, friction=10.0, max_force=10.0):
        self.mass = mass              # kg
        self.friction = friction      # b, in N for each m/s
        self.max_force = max_force    # N, both wheels together
        self.v = 0.0                  # speed, m/s
        self.x = 0.0                  # position, m

    def step(self, force, dt):
        force = max(-self.max_force, min(self.max_force, force))
        net_force = force - self.friction * self.v
        acceleration = net_force / self.mass
        self.v += acceleration * dt
        self.x += self.v * dt
        return acceleration
