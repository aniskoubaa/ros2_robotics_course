# ros2_robotics_course — reactive_nav_py/obstacle_avoider.py
# Reactive obstacle avoidance for TurtleBot3: the thin ROS node.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.

"""
Reactive obstacle avoidance for TurtleBot3: the thin ROS node.

Course 2, lesson "Obstacle Avoidance on TurtleBot3".

    ros2 launch turtlebot3_gazebo turtlebot3_world.launch.py   # terminal 1
    ros2 run reactive_nav_py obstacle_avoider                     # terminal 2

The rules live in pure modules (tested headless):
    scan_sectors.py   valid / no-return / invalid beams; CLEAR, BLOCKED, UNKNOWN
    avoid_logic.py    FORWARD / TURN with 0.50 m and 0.70 m; UNKNOWN -> stop
    watchdog.py       no scan for 0.5 s -> stop
    cmd_vel.py        publish the type /cmd_vel carries (TwistStamped on Jazzy TB3)
"""

import signal

import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from rclpy.signals import SignalHandlerOptions
from reactive_nav_py.avoid_logic import Avoider, FRONT, LEFT, RIGHT
from reactive_nav_py.cmd_vel import CmdVel
from reactive_nav_py.scan_sectors import scan_sector
from reactive_nav_py.watchdog import SCAN_TIMEOUT, Watchdog
from sensor_msgs.msg import LaserScan


class ObstacleAvoider(Node):

    def __init__(self, **kwargs):
        super().__init__('obstacle_avoider', **kwargs)
        type_name = self.declare_parameter('cmd_vel_type', 'auto').value
        self.cmd = CmdVel(self, 'cmd_vel', type_name)
        self.avoider = Avoider()
        self.watchdog = Watchdog(SCAN_TIMEOUT)
        self.create_subscription(
            LaserScan, 'scan', self.on_scan, qos_profile_sensor_data)
        self.create_timer(0.1, self.check_scan)  # 10 Hz watchdog
        self.last_key = None

    def on_scan(self, scan):                # one scan in ...
        self.watchdog.fed()
        front = scan_sector(scan, *FRONT)
        left = scan_sector(scan, *LEFT)
        right = scan_sector(scan, *RIGHT)
        v, omega, reason = self.avoider.step(front, left, right)
        self.cmd.send(v, omega)             # ... one command out
        self.report(reason)

    def check_scan(self):         # a timer calls it every 0.1 s
        if self.watchdog.stale():           # no scan for 0.5 s
            self.cmd.send(0.0, 0.0)
            age = self.watchdog.age()
            why = 'no /scan yet' if age is None else f'no /scan for {age:.1f} s'
            self.report(f'STALE: {why} -> stop')

    def report(self, reason):
        """Log when the kind of decision changes, not on every scan."""
        key = reason.split(':')[0]
        if key != self.last_key:
            # One call site per severity: rclpy refuses to change it.
            if key in ('FORWARD', 'TURN'):
                self.get_logger().info(reason)
            else:
                self.get_logger().warning(reason)
            self.last_key = key


def main(args=None):
    # Keep the context alive on Ctrl+C: the stop must go out.
    rclpy.init(args=args,
               signal_handler_options=SignalHandlerOptions.NO)
    signal.signal(signal.SIGTERM, signal.default_int_handler)
    node = ObstacleAvoider()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.cmd.stop(times=5)    # a topic does not retry
        node.get_logger().info('shutdown: zero velocity sent 5 times')
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
