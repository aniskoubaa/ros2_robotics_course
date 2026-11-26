# ros2_robotics_course — bug_algorithms_py/test/test_bug_node.py
# The Bug2 node on a real (headless) ROS 2 graph, in its own domain.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.

"""
The Bug2 node on a real (headless) ROS 2 graph, in its own domain.

A rig node plays the robot: it publishes /odom and /scan and records
/cmd_vel (TwistStamped, as on the Jazzy TurtleBot3). Checks: no odometry ->
zero; odometry + open scan -> drives toward G; all-NaN scan -> zero; at G ->
zero; odometry stops -> zero within about 0.5 s.
"""

import math
import time

from geometry_msgs.msg import TwistStamped
from nav_msgs.msg import Odometry
import rclpy
from rclpy.executors import SingleThreadedExecutor
from rclpy.parameter import Parameter
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import LaserScan

DOMAIN = 126


def make_scan(value):
    s = LaserScan()
    s.angle_min = 0.0
    s.angle_increment = 2.0 * math.pi / 360
    s.angle_max = s.angle_increment * 359
    s.range_min, s.range_max = 0.12, 3.5
    s.ranges = [value] * 360
    return s


def make_odom(x, y):
    o = Odometry()
    o.header.frame_id = 'odom'
    o.pose.pose.position.x, o.pose.pose.position.y = x, y
    o.pose.pose.orientation.w = 1.0              # yaw 0: facing +x
    return o


def test_bug_node_inputs_and_stops():
    from bug_algorithms_py.bug_node import BugNode
    context = rclpy.Context()
    rclpy.init(context=context, domain_id=DOMAIN)
    try:
        rig = rclpy.create_node('rig', context=context)
        cmds = []
        rig.create_subscription(
            TwistStamped, 'cmd_vel',
            lambda m: cmds.append((time.monotonic(), m.twist.linear.x, m.twist.angular.z)), 10)
        scan_pub = rig.create_publisher(LaserScan, 'scan', qos_profile_sensor_data)
        odom_pub = rig.create_publisher(Odometry, 'odom', 10)
        node = BugNode('bug2', context=context, parameter_overrides=[
            Parameter('goal_x', value=2.0), Parameter('goal_y', value=0.0)])
        assert node.cmd.msg_type is TwistStamped
        ex = SingleThreadedExecutor(context=context)
        ex.add_node(rig)
        ex.add_node(node)

        def run(seconds, scan=None, pose=None):
            end, nxt = time.monotonic() + seconds, time.monotonic()
            while time.monotonic() < end:
                if time.monotonic() >= nxt:
                    if pose is not None:
                        odom_pub.publish(make_odom(*pose))
                    if scan is not None:
                        scan_pub.publish(make_scan(scan))
                    nxt += 0.2
                ex.spin_once(timeout_sec=0.02)

        run(1.0, scan=2.0)                                   # no /odom yet
        assert cmds and all((v, w) == (0.0, 0.0) for _, v, w in cmds)

        run(1.0, scan=2.0, pose=(0.0, 0.0))                  # free: drive to G
        assert cmds[-1][1] == 0.15 and node.bug.state == 'GO_TO_GOAL'

        run(1.0, scan=float('nan'), pose=(0.5, 0.0))         # blind: stop
        assert cmds[-1][1:] == (0.0, 0.0)

        run(1.0, scan=2.0, pose=(0.5, 0.0))
        assert cmds[-1][1] > 0.0
        t_last = time.monotonic()
        run(1.2, scan=2.0)                                   # /odom stops
        after = [(t, v, w) for t, v, w in cmds if t > t_last]
        assert after and after[-1][1:] == (0.0, 0.0)
        first_zero = next(t for t, v, w in after if (v, w) == (0.0, 0.0))
        assert first_zero - t_last < 0.8

        run(1.0, scan=2.0, pose=(1.95, 0.0))                 # at G
        assert node.bug.state == 'DONE' and cmds[-1][1:] == (0.0, 0.0)
        ex.shutdown()
        node.destroy_node()
        rig.destroy_node()
    finally:
        rclpy.try_shutdown(context=context)
