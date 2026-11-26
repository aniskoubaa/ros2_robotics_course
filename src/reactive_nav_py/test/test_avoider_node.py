# ros2_robotics_course — reactive_nav_py/test/test_avoider_node.py
# The real node on a real (headless) ROS 2 graph, in its own domain.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.

"""
The real node on a real (headless) ROS 2 graph, in its own domain.

1. /cmd_vel type: a TwistStamped subscriber is on the graph -> the node
   publishes TwistStamped (the Jazzy TurtleBot3 case).
2. Open scan -> FORWARD; all-NaN scan -> zero; scans stop -> zero within
   about 0.5 s (watchdog), and zeros keep coming.
3. Ctrl+C (SIGINT) on the executable -> the last messages are zeros and
   the process exits cleanly.
"""

import math
import os
import signal
import subprocess
import sys
import time

from geometry_msgs.msg import TwistStamped
import rclpy
from rclpy.executors import SingleThreadedExecutor
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import LaserScan

DOMAIN = 123


def make_scan(value):
    s = LaserScan()
    s.angle_min = 0.0
    s.angle_increment = 2.0 * math.pi / 360
    s.angle_max = s.angle_increment * 359
    s.range_min, s.range_max = 0.12, 3.5
    s.ranges = [value] * 360
    return s


class Rig:
    """A test node that plays the robot: publishes /scan, records /cmd_vel."""

    def __init__(self, context):
        self.node = rclpy.create_node('rig', context=context)
        self.cmds = []
        self.node.create_subscription(TwistStamped, 'cmd_vel', self.on_cmd, 10)
        self.scan_pub = self.node.create_publisher(LaserScan, 'scan', qos_profile_sensor_data)

    def on_cmd(self, msg):
        self.cmds.append((time.monotonic(), msg.twist.linear.x, msg.twist.angular.z))


def spin_for(executor, seconds, every=None, action=None):
    end = time.monotonic() + seconds
    next_t = time.monotonic()
    while time.monotonic() < end:
        if action is not None and time.monotonic() >= next_t:
            action()
            next_t += every
        executor.spin_once(timeout_sec=0.02)


def test_node_type_forward_unknown_and_watchdog():
    from reactive_nav_py.obstacle_avoider import ObstacleAvoider
    context = rclpy.Context()
    rclpy.init(context=context, domain_id=DOMAIN)
    try:
        rig = Rig(context)
        node = ObstacleAvoider(context=context)
        assert node.cmd.msg_type is TwistStamped
        ex = SingleThreadedExecutor(context=context)
        ex.add_node(rig.node)
        ex.add_node(node)

        spin_for(ex, 1.5, 0.2, lambda: rig.scan_pub.publish(make_scan(2.0)))
        assert rig.cmds and rig.cmds[-1][1:] == (0.15, 0.0)

        spin_for(ex, 1.0, 0.2, lambda: rig.scan_pub.publish(make_scan(float('nan'))))
        assert rig.cmds[-1][1:] == (0.0, 0.0)

        spin_for(ex, 1.0, 0.2, lambda: rig.scan_pub.publish(make_scan(2.0)))
        assert rig.cmds[-1][1:] == (0.15, 0.0)
        last_forward = rig.cmds[-1][0]

        spin_for(ex, 1.2)                        # no more scans
        zeros = [t for t, v, w in rig.cmds if t > last_forward and (v, w) == (0.0, 0.0)]
        assert zeros, 'watchdog sent no stop'
        delay = zeros[0] - last_forward
        assert 0.4 < delay < 0.8, delay           # 0.5 s timeout, 10 Hz timer
        assert len(zeros) >= 4                    # keeps stopping
        assert all((v, w) == (0.0, 0.0) for t, v, w in rig.cmds if t > last_forward)
        ex.shutdown()
        node.destroy_node()
        rig.node.destroy_node()
    finally:
        rclpy.try_shutdown(context=context)


def test_ctrl_c_sends_stop():
    env = dict(os.environ, ROS_DOMAIN_ID=str(DOMAIN + 1))
    proc = subprocess.Popen(
        [sys.executable, '-m', 'reactive_nav_py.obstacle_avoider'],
        env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    context = rclpy.Context()
    rclpy.init(context=context, domain_id=DOMAIN + 1)
    try:
        rig = Rig(context)
        ex = SingleThreadedExecutor(context=context)
        ex.add_node(rig.node)
        publish = (lambda: rig.scan_pub.publish(make_scan(2.0)))
        spin_for(ex, 6.0, 0.2, publish)          # startup + type resolution
        assert any(v == 0.15 for _, v, _ in rig.cmds), 'node never drove'
        proc.send_signal(signal.SIGINT)
        t_sig = time.monotonic()
        spin_for(ex, 1.5, 0.2, publish)          # scans keep coming
        out, _ = proc.communicate(timeout=5)
        assert proc.returncode == 0, out
        assert 'zero velocity sent 5 times' in out
        after = [(v, w) for t, v, w in rig.cmds if t > t_sig]
        assert after and after[-1] == (0.0, 0.0), after
        ex.shutdown()
        rig.node.destroy_node()
    finally:
        if proc.poll() is None:
            proc.kill()
        rclpy.try_shutdown(context=context)
