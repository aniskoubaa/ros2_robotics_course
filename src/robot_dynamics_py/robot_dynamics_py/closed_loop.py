# ros2_robotics_course — robot_dynamics_py/closed_loop.py
# The force from the model, plus feedback: measure the real speed, and correct the force.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 run robot_dynamics_py closed_loop                       # the real robot is like the model
#   ros2 run robot_dynamics_py closed_loop --real-mass 40        # a load on the robot
#   ros2 run robot_dynamics_py closed_loop --real-friction 20    # a soft carpet
import argparse

from robot_dynamics_py.open_loop import FRICTION, MASS, force_for, plan
from robot_dynamics_py.straight_robot import StraightRobot

GAIN = 100.0    # N for each m/s of error


def drive(robot, seconds, gain=GAIN, dt=0.01):
    """In each step: measure the speed, compute the error, correct the force."""
    rows = []
    for i in range(round(seconds / dt) + 1):
        speed, acceleration = plan(i * dt)
        error = speed - robot.v
        force = force_for(speed, acceleration) + gain * error
        rows.append((i * dt, speed, robot.v, force))
        robot.step(force, dt)              # the robot limits the force to 10 N
    return rows


def main(args=None):
    parser = argparse.ArgumentParser()
    parser.add_argument('--real-mass', type=float, default=MASS, help='kg')
    parser.add_argument('--real-friction', type=float, default=FRICTION, help='N for each m/s')
    parser.add_argument('--gain', type=float, default=GAIN, help='N for each m/s of error')
    parser.add_argument('--seconds', type=float, default=5.0)
    options = parser.parse_args(args)

    robot = StraightRobot(options.real_mass, options.real_friction)
    print('time (s)   force (N)   we want (m/s)   real speed (m/s)')
    for t, speed, real, force in drive(robot, options.seconds, options.gain)[::100]:
        force = max(-robot.max_force, min(robot.max_force, force))
        print(f'{t:8.1f}   {force:9.1f}   {speed:13.2f}   {real:16.2f}')


if __name__ == '__main__':
    main()
