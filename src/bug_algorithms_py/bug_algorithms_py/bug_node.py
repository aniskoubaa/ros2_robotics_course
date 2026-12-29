# ros2_robotics_course — bug_algorithms_py/bug_node.py
# Bug0, Bug1 and Bug2 on TurtleBot3: one thin ROS node around the pure logic.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.

"""
Bug0, Bug1 and Bug2 on TurtleBot3: one thin ROS node around the pure logic.

Course 2, module "Bug Algorithms".

    ros2 launch course_worlds bug_world.launch.py                      # terminal 1
    ros2 run bug_algorithms_py bug2 --ros-args -p goal_x:=5.0 -p goal_y:=0.0

/odom gives the pose, /scan the sectors (same validity rules as the obstacle
avoider of reactive_nav_py), /cmd_vel gets the type the graph reports (TwistStamped
on the Jazzy TurtleBot3). No scan or no odometry for 0.5 s: zero velocity.
Ctrl+C: zero velocity five times, then exit.

The node also publishes /bug_markers for RViz: the m-line from S to G, the
goal, every hit point H (red), every leave point L (green) and the path.
"""

import math
import signal

from bug_algorithms_py.bug0_logic import Bug0
from bug_algorithms_py.bug1_logic import Bug1
from bug_algorithms_py.bug2_logic import Bug2
from bug_algorithms_py.bug_common import (
    FRONT, goal_cone, LEFT, RIGHT, yaw_from_quaternion)
from geometry_msgs.msg import Point
from nav_msgs.msg import Odometry
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from rclpy.signals import SignalHandlerOptions
from reactive_nav_py.cmd_vel import CmdVel
from reactive_nav_py.scan_sectors import scan_sector
from reactive_nav_py.watchdog import SCAN_TIMEOUT, Watchdog
from sensor_msgs.msg import LaserScan
from visualization_msgs.msg import Marker, MarkerArray

ALGORITHMS = {'bug0': Bug0, 'bug1': Bug1, 'bug2': Bug2}


class BugNode(Node):

    def __init__(self, algorithm='bug2', **kwargs):
        super().__init__(f'{algorithm}_node', **kwargs)
        gx = self.declare_parameter('goal_x', 5.0).value
        gy = self.declare_parameter('goal_y', 0.0).value
        type_name = self.declare_parameter('cmd_vel_type', 'auto').value
        self.algorithm = algorithm
        self.bug = ALGORITHMS[algorithm]((gx, gy))   # G, in the odom frame
        self.cmd = CmdVel(self, 'cmd_vel', type_name)
        self.pose = None                             # (x, y, yaw) from /odom
        self.path = []                               # for the RViz trail
        self.scan_dog = Watchdog(SCAN_TIMEOUT)
        self.odom_dog = Watchdog(SCAN_TIMEOUT)
        self.create_subscription(Odometry, 'odom', self.on_odom, 10)
        self.create_subscription(
            LaserScan, 'scan', self.on_scan, qos_profile_sensor_data)
        self.markers = self.create_publisher(MarkerArray, 'bug_markers', 10)
        self.create_timer(0.1, self.check_inputs)    # 10 Hz watchdog
        self.create_timer(0.5, self.publish_markers)
        self.last_key = None
        self.get_logger().info(
            f'{self.bug.name} to G = ({gx:.2f}, {gy:.2f}) in the odom frame')

    def on_odom(self, msg):
        p, q = msg.pose.pose.position, msg.pose.pose.orientation
        self.pose = (p.x, p.y, yaw_from_quaternion(q.x, q.y, q.z, q.w))
        self.odom_dog.fed()
        if not self.path or math.dist(self.path[-1], self.pose[:2]) > 0.05:
            self.path.append(self.pose[:2])

    def on_scan(self, scan):                         # one scan in ...
        self.scan_dog.fed()
        if self.odom_dog.stale():
            return                                   # check_inputs() stops the robot
        front = scan_sector(scan, *FRONT)
        right = scan_sector(scan, *RIGHT)
        if self.algorithm == 'bug0':
            cone = scan_sector(scan, *goal_cone(self.pose, self.bug.goal))
            v, omega, reason = self.bug.step(self.pose, front, right, cone)
        elif self.algorithm == 'bug1':
            left = scan_sector(scan, *LEFT)
            v, omega, reason = self.bug.step(self.pose, front, right, left)
        else:
            v, omega, reason = self.bug.step(self.pose, front, right)
        self.cmd.send(v, omega)                      # ... one command out
        self.report(reason)

    def check_inputs(self):
        for name, dog in (('/scan', self.scan_dog), ('/odom', self.odom_dog)):
            if dog.stale():
                self.cmd.send(0.0, 0.0)
                age = dog.age()
                why = f'no {name} yet' if age is None else f'no {name} for {age:.1f} s'
                self.report(f'STALE: {why} -> stop')
                return

    def report(self, reason):
        """Log when the label changes (HIT, LEAVE, DONE ...), not on every scan."""
        key = reason.split(':')[0]
        if key != self.last_key:
            # One call site per severity: rclpy refuses to change it.
            if key in ('UNKNOWN', 'STALE', 'UNREACHABLE'):
                self.get_logger().warning(reason)
            else:
                self.get_logger().info(reason)
            self.last_key = key

    def publish_markers(self):
        """Draw S-G, H, L and the path in the odom frame, for RViz."""
        if self.bug.start is None:
            return
        array = MarkerArray()
        line = [self.bug.start, self.bug.goal]
        blue, yellow, red, green, black = (
            (0.2, 0.4, 1.0), (1.0, 0.8, 0.0), (0.9, 0.1, 0.1), (0.1, 0.8, 0.2), (0.1, 0.1, 0.1))
        array.markers = [
            self.marker(0, Marker.LINE_STRIP, line, blue, 0.03),           # S-G
            self.marker(1, Marker.SPHERE_LIST, [self.bug.goal], yellow, 0.2),
            self.marker(2, Marker.SPHERE_LIST, self.bug.hits, red, 0.14),    # H
            self.marker(3, Marker.SPHERE_LIST, self.bug.leaves, green, 0.14),  # L
            self.marker(4, Marker.LINE_STRIP, self.path, black, 0.02),     # path
        ]
        self.markers.publish(array)

    def marker(self, marker_id, kind, points, rgb, size):
        m = Marker()
        m.header.frame_id = 'odom'
        m.header.stamp = self.get_clock().now().to_msg()
        m.ns, m.id, m.type = 'bug', marker_id, kind
        enough = 2 if kind == Marker.LINE_STRIP else 1
        m.action = Marker.ADD if len(points) >= enough else Marker.DELETE
        m.pose.orientation.w = 1.0
        m.scale.x = m.scale.y = m.scale.z = size
        m.color.r, m.color.g, m.color.b, m.color.a = rgb[0], rgb[1], rgb[2], 1.0
        m.points = [Point(x=float(x), y=float(y), z=0.02) for x, y in points]
        return m


def run(algorithm, args=None):
    rclpy.init(args=args, signal_handler_options=SignalHandlerOptions.NO)
    signal.signal(signal.SIGTERM, signal.default_int_handler)
    node = BugNode(algorithm)
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.cmd.stop(times=5)                       # a topic does not retry
        node.get_logger().info('shutdown: zero velocity sent 5 times')
        node.destroy_node()
        rclpy.try_shutdown()


def main_bug0(args=None):
    run('bug0', args)


def main_bug1(args=None):
    run('bug1', args)


def main_bug2(args=None):
    run('bug2', args)
