# ros2_robotics_course — robot_sensors_py/imu_reader.py
# Lesson "The Inertial Measurement Unit":
# Read /imu and print the heading, the turn rate and the forward acceleration.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 launch turtlebot3_gazebo turtlebot3_world.launch.py
#   ros2 run robot_sensors_py imu_reader
import math

import rclpy
from rclpy.node import Node
from rclpy.signals import SignalHandlerOptions
from sensor_msgs.msg import Imu

from robot_sensors_py.sensor_math import yaw_from_quaternion


class ImuReader(Node):

    def __init__(self):
        super().__init__('imu_reader')
        self.imu_subscriber = self.create_subscription(
            Imu, '/imu', self.imu_callback, 10)

    def imu_callback(self, msg):
        q = msg.orientation
        yaw = yaw_from_quaternion(q.x, q.y, q.z, q.w)
        self.get_logger().info(
            f'yaw={math.degrees(yaw):7.1f} deg   '
            f'turn={msg.angular_velocity.z:6.2f} rad/s   '
            f'acc x={msg.linear_acceleration.x:6.2f}   '
            f'acc z={msg.linear_acceleration.z:6.2f} m/s^2',
            throttle_duration_sec=1.0)


def main(args=None):
    # We handle Ctrl-C ourselves (KeyboardInterrupt), so the node always ends cleanly.
    rclpy.init(args=args, signal_handler_options=SignalHandlerOptions.NO)
    node = ImuReader()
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
