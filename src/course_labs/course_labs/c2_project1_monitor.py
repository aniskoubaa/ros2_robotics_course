# ros2_robotics_course — course_labs/c2_project1_monitor.py
# Course 2, Project 1: measure a square, and say if it is good enough (given, do not change).
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ./course monitor c2_project1      start it BEFORE your program, with the robot at rest
import math
import time

import rclpy
from rclpy.node import Node
from rclpy.signals import SignalHandlerOptions
from nav_msgs.msg import Odometry

SIDE = 1.0                 # m
CORNER_LIMIT = 0.05        # m: the path passes this close to each corner
END_LIMIT = 0.05           # m: distance between the start and the end
ANGLE_LIMIT = 3.0          # degrees: direction at the end
STILL = 2.0                # s without motion: the run is finished


def to_start_frame(path):
    """Poses (x, y, theta) as seen from the first pose."""
    x0, y0, t0 = path[0]
    c, s = math.cos(t0), math.sin(t0)
    return [(c * (x - x0) + s * (y - y0), -s * (x - x0) + c * (y - y0), t - t0)
            for x, y, t in path]


def measure(path):
    """A list of poses (x, y, theta) -> the numbers of the report."""
    p = to_start_frame(path)
    length = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(p, p[1:]))
    corners = [min(math.hypot(x - cx, y - cy) for x, y, _ in p)
               for cx, cy in ((SIDE, 0.0), (SIDE, SIDE), (0.0, SIDE))]
    x, y, t = p[-1]
    angle = abs(math.degrees(math.atan2(math.sin(t), math.cos(t))))
    end = math.hypot(x, y)
    good = (max(corners) <= CORNER_LIMIT and end <= END_LIMIT and angle <= ANGLE_LIMIT
            and length > 3.5 * SIDE)
    return {'length': length, 'corners': corners, 'end': end, 'angle': angle, 'good': good}


class Monitor(Node):

    def __init__(self):
        super().__init__('c2_project1_monitor')
        self.path = []
        self.first_move = self.last_move = None
        self.create_subscription(Odometry, '/odom', self.odom_callback, 10)
        print('waiting for /odom', flush=True)

    def odom_callback(self, msg):
        if not self.path:
            print('monitor ready: start your program now', flush=True)
        q = msg.pose.pose.orientation
        p = msg.pose.pose.position
        self.path.append((p.x, p.y, 2.0 * math.atan2(q.z, q.w)))
        t = msg.twist.twist
        if abs(t.linear.x) > 0.005 or abs(t.angular.z) > 0.02:
            self.last_move = time.monotonic()
            self.first_move = self.first_move or self.last_move

    def finished(self):
        return self.last_move is not None and time.monotonic() - self.last_move > STILL


def main(args=None):
    rclpy.init(args=args, signal_handler_options=SignalHandlerOptions.NO)
    node = Monitor()
    try:
        while rclpy.ok() and not node.finished():
            rclpy.spin_once(node, timeout_sec=0.1)
    except KeyboardInterrupt:
        pass
    if node.first_move is None:
        print('no motion seen')
    else:
        m = measure(node.path)
        print('---- c2_project1 summary ----')
        print(f'duration            {node.last_move - node.first_move:6.1f} s')
        print(f'path length         {m["length"]:6.2f} m')
        print('distance to corners ' + '  '.join(f'{c:.3f}' for c in m['corners'])
              + f' m   (limit {CORNER_LIMIT:.2f})')
        print(f'end to start        {m["end"]:6.3f} m   (limit {END_LIMIT:.2f})')
        print(f'direction error     {m["angle"]:6.1f} deg (limit {ANGLE_LIMIT:.0f})')
        print('RESULT: ' + ('PASS' if m['good'] else 'NOT YET'))
    node.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()
