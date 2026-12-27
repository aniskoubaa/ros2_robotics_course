# ros2_robotics_course — robot_dynamics_py/open_loop.py
# Compute the force from the model (feedforward), and send it to a robot that can be different.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 run robot_dynamics_py open_loop                       # the real robot is like the model
#   ros2 run robot_dynamics_py open_loop --real-mass 40        # a load on the robot
#   ros2 run robot_dynamics_py open_loop --real-friction 20    # a soft carpet
import argparse

from robot_dynamics_py.straight_robot import StraightRobot

MASS = 20.0        # kg: what our model believes
FRICTION = 10.0    # N for each m/s: what our model believes
SPEED = 0.5        # m/s: the speed that we want
RAMP = 2.0         # s: the time to reach it


def plan(t):
    """The speed and the acceleration that we want at time t."""
    if t < RAMP:
        return SPEED * t / RAMP, SPEED / RAMP
    return SPEED, 0.0


def force_for(speed, acceleration):
    """The model, used backward: from the motion to the force."""
    return MASS * acceleration + FRICTION * speed


def drive(robot, seconds, dt=0.01):
    """Send the computed force to the robot. Nobody looks at the real speed."""
    rows = []
    for i in range(round(seconds / dt) + 1):
        speed, acceleration = plan(i * dt)
        force = force_for(speed, acceleration)
        rows.append((i * dt, speed, robot.v, force))
        robot.step(force, dt)
    return rows


def main(args=None):
    parser = argparse.ArgumentParser()
    parser.add_argument('--real-mass', type=float, default=MASS, help='kg')
    parser.add_argument('--real-friction', type=float, default=FRICTION, help='N for each m/s')
    parser.add_argument('--seconds', type=float, default=5.0)
    options = parser.parse_args(args)

    rows = drive(StraightRobot(options.real_mass, options.real_friction), options.seconds)
    print('time (s)   force (N)   we want (m/s)   real speed (m/s)')
    for t, speed, real, force in rows[::100]:
        print(f'{t:8.1f}   {force:9.1f}   {speed:13.2f}   {real:16.2f}')


if __name__ == '__main__':
    main()
