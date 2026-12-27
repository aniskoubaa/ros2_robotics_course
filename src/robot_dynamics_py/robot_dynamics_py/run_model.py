# ros2_robotics_course — robot_dynamics_py/run_model.py
# Run the straight model with a constant force, and print a table. No ROS node is needed.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 run robot_dynamics_py run_model --dt 0.1 --seconds 5
import argparse

from robot_dynamics_py.straight_robot import StraightRobot


def main(args=None):
    parser = argparse.ArgumentParser()
    parser.add_argument('--mass', type=float, default=20.0, help='kg')
    parser.add_argument('--friction', type=float, default=10.0, help='N for each m/s')
    parser.add_argument('--force', type=float, default=10.0, help='N')
    parser.add_argument('--dt', type=float, default=0.1, help='time step, s')
    parser.add_argument('--seconds', type=float, default=5.0)
    parser.add_argument('--every', type=float, default=1.0, help='print every ... seconds')
    options = parser.parse_args(args)

    robot = StraightRobot(options.mass, options.friction)
    steps = round(options.seconds / options.dt)
    print_every = max(1, round(options.every / options.dt))
    print('time (s)   speed (m/s)   position (m)')
    for i in range(steps + 1):
        if i % print_every == 0:
            print(f'{i * options.dt:8.1f}   {robot.v:11.2f}   {robot.x:12.2f}')
        robot.step(options.force, options.dt)


if __name__ == '__main__':
    main()
