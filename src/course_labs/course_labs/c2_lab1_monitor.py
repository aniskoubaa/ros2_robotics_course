# ros2_robotics_course — course_labs/c2_lab1_monitor.py
# Course 2, Lab 1: measure one turtlesim run (time, path length, final error) for the report.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 run course_labs c2_lab1_monitor 8 8      # the goal you will send
#   ros2 run course_labs c2_lab1_monitor          # no goal: time and path only
#
# The run starts when the turtle first moves and ends when it has been still
# for 2 seconds. The summary is printed and saved in $COURSE_LAB_DIR (default:
# the current folder) as c2_lab1_run_<time>.txt, with the path in a .csv file.
import math
import os
import sys
import time

import rclpy
from rclpy.node import Node
from rclpy.signals import SignalHandlerOptions
from turtlesim.msg import Pose

STILL_SPEED = 0.01    # m/s and rad/s: below this the turtle is "still"
STILL_TIME = 2.0      # s


class LabMonitor(Node):

    def __init__(self, goal):
        super().__init__('c2_lab1_monitor')
        self.goal = goal
        self.path = []                 # (t, x, y, theta)
        self.start_time = None
        self.last_motion = None
        self.done = False
        self.create_subscription(Pose, '/turtle1/pose', self.pose_callback, 10)
        self.get_logger().info('monitor ready: start your program now')

    def pose_callback(self, msg):
        now = time.monotonic()
        moving = abs(msg.linear_velocity) > STILL_SPEED or \
            abs(msg.angular_velocity) > STILL_SPEED
        if self.start_time is None:
            if not moving:
                return
            self.start_time = now
            self.get_logger().info('the turtle moves: measuring ...')
        self.path.append((now - self.start_time, msg.x, msg.y, msg.theta))
        if moving:
            self.last_motion = now
        elif now - self.last_motion > STILL_TIME:
            self.done = True

    def summary(self):
        if not self.path:
            return 'no motion seen'
        length = sum(math.hypot(b[1] - a[1], b[2] - a[2])
                     for a, b in zip(self.path, self.path[1:]))
        t_end, x, y, theta = self.path[-1]
        duration = max(0.0, t_end - STILL_TIME) if self.done else t_end
        lines = [
            'C2 Lab 1 run',
            f'  duration           {duration:.1f} s',
            f'  path length        {length:.2f} m',
            f'  final pose         x={x:.2f} y={y:.2f} theta={math.degrees(theta):.0f} deg',
        ]
        if self.goal is not None:
            gx, gy = self.goal
            sx, sy = self.path[0][1], self.path[0][2]
            straight = math.hypot(gx - sx, gy - sy)
            error = math.hypot(gx - x, gy - y)
            lines += [
                f'  goal               ({gx}, {gy})',
                f'  straight line      {straight:.2f} m',
                f'  final error        {error:.3f} m',
                f'  goal reached       {"YES" if error < 0.15 else "NO"} (error < 0.15 m)',
            ]
        return '\n'.join(lines)

    def save(self, text):
        folder = os.environ.get('COURSE_LAB_DIR', os.getcwd())
        os.makedirs(folder, exist_ok=True)
        stamp = time.strftime('%Y%m%d_%H%M%S')
        base = os.path.join(folder, f'c2_lab1_run_{stamp}')
        with open(base + '.txt', 'w') as f:
            f.write(text + '\n')
        with open(base + '.csv', 'w') as f:
            f.write('t,x,y,theta\n')
            for t, x, y, theta in self.path:
                f.write(f'{t:.3f},{x:.4f},{y:.4f},{theta:.4f}\n')
        return base


def main(args=None):
    rclpy.init(args=args, signal_handler_options=SignalHandlerOptions.NO)
    argv = rclpy.utilities.remove_ros_args(sys.argv)[1:]
    goal = (float(argv[0]), float(argv[1])) if len(argv) >= 2 else None
    node = LabMonitor(goal)
    try:
        while rclpy.ok() and not node.done:
            rclpy.spin_once(node, timeout_sec=0.1)
    except KeyboardInterrupt:
        pass                      # Ctrl-C: still print what was measured
    text = node.summary()
    print(text)
    if node.path:
        print(f'saved {node.save(text)}.txt and .csv')
    node.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()
