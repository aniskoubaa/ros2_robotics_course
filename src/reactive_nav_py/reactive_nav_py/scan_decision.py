# ros2_robotics_course — reactive_nav_py/scan_decision.py
# Read the laser scan and print what the robot should do. It does not move the robot.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.

"""
Read the laser scan and print what the robot should do. It does not move the robot.

Course 2, lesson "Reading the Laser Scan": the first half of obstacle avoidance.

    ros2 launch turtlebot3_gazebo turtlebot3_world.launch.py   # terminal 1
    ros2 run reactive_nav_py scan_decision                     # terminal 2
    ros2 run turtlebot3_teleop teleop_keyboard                 # terminal 3: you drive

360 ranges -> three sectors -> the nearest range of each -> one decision.
obstacle_avoider (the next lesson) uses the same sectors and the same distance, and
it sends the velocity too.
"""

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from reactive_nav_py.avoid_logic import FRONT, LEFT, RIGHT, side_score, STOP_DIST
from reactive_nav_py.scan_sectors import scan_sector, UNKNOWN
from sensor_msgs.msg import LaserScan


def decide(front, left, right):
    """Return the decision for one scan's three SectorReports."""
    if front.status(STOP_DIST) == UNKNOWN:
        return 'STOP'
    if front.nearest >= STOP_DIST:
        return 'DRIVE'
    if side_score(left) >= side_score(right):
        return 'TURN LEFT'
    return 'TURN RIGHT'


def text(report):
    """Return the nearest range as text, or ? when the laser does not know."""
    return f'{report.nearest:.2f}' if report.known else '?'


class ScanDecision(Node):

    def __init__(self):
        super().__init__('scan_decision')
        self.create_subscription(
            LaserScan, 'scan', self.on_scan, qos_profile_sensor_data)

    def on_scan(self, scan):
        front = scan_sector(scan, *FRONT)
        left = scan_sector(scan, *LEFT)
        right = scan_sector(scan, *RIGHT)
        self.get_logger().info(
            f'front {text(front)}  left {text(left)}  right {text(right)}'
            f'  -> {decide(front, left, right)}',
            throttle_duration_sec=0.5)


def main(args=None):
    rclpy.init(args=args)
    node = ScanDecision()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
