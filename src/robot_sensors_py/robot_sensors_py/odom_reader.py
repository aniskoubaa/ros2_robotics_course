# ros2_robotics_course — robot_sensors_py/odom_reader.py
# Lessons "Encoders and Odometry" and "GPS and Odometry":
# Read /odom from the TurtleBot3 and print x, y and the heading (yaw).
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 launch turtlebot3_gazebo turtlebot3_world.launch.py
#   ros2 run robot_sensors_py odom_reader
import math

import rclpy
from rclpy.node import Node
from rclpy.signals import SignalHandlerOptions
from nav_msgs.msg import Odometry

from robot_sensors_py.sensor_math import yaw_from_quaternion


class OdomReader(Node):

    def __init__(self):
        super().__init__('odom_reader')
        self.odom_subscriber = self.create_subscription(
            Odometry, '/odom', self.odom_callback, 10)

    def odom_callback(self, msg):
        # the pose: where the wheels think the robot is
        x = msg.pose.pose.position.x
        y = msg.pose.pose.position.y
        q = msg.pose.pose.orientation
        yaw = yaw_from_quaternion(q.x, q.y, q.z, q.w)
        # the twist: how fast the robot moves, in its own frame
        v = msg.twist.twist.linear.x
        w = msg.twist.twist.angular.z
        self.get_logger().info(
            f'x={x:6.2f} m  y={y:6.2f} m  '
            f'yaw={math.degrees(yaw):7.1f} deg  '
            f'v={v:5.2f} m/s  w={w:5.2f} rad/s',
            throttle_duration_sec=1.0)


def main(args=None):
    # We handle Ctrl-C ourselves (KeyboardInterrupt), so the node always ends cleanly.
    rclpy.init(args=args, signal_handler_options=SignalHandlerOptions.NO)
    node = OdomReader()
    try:
        # spin in small steps, so Ctrl-C is seen even when no message arrives
        while rclpy.ok():
            rclpy.spin_once(node, timeout_sec=0.1)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()
