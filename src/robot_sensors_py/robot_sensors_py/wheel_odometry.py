# ros2_robotics_course — robot_sensors_py/wheel_odometry.py
# Lesson "Differential Drive Kinematics":
# Our own odometry from the wheel speeds in /joint_states, printed next to /odom.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 launch turtlebot3_gazebo turtlebot3_world.launch.py
#   ros2 run robot_sensors_py wheel_odometry
#   ros2 run turtlebot3_teleop teleop_keyboard      (drive, and compare the two poses)
import math

import rclpy
from rclpy.node import Node
from rclpy.signals import SignalHandlerOptions
from nav_msgs.msg import Odometry
from sensor_msgs.msg import JointState

from robot_sensors_py.diff_drive import forward, integrate
from robot_sensors_py.sensor_math import yaw_from_quaternion


class WheelOdometry(Node):

    def __init__(self):
        super().__init__('wheel_odometry')
        self.x, self.y, self.theta = 0.0, 0.0, 0.0
        self.last_time = None
        self.odom = None
        self.create_subscription(JointState, '/joint_states', self.joints_callback, 10)
        self.create_subscription(Odometry, '/odom', self.odom_callback, 10)

    def odom_callback(self, msg):
        self.odom = msg.pose.pose

    def joints_callback(self, msg):
        speeds = dict(zip(msg.name, msg.velocity))
        left = speeds.get('wheel_left_joint')
        right = speeds.get('wheel_right_joint')
        if left is None or right is None:
            return
        t = msg.header.stamp
        now = t.sec + t.nanosec * 1e-9
        if self.last_time is None:
            self.last_time = now
            return
        dt = now - self.last_time
        self.last_time = now
        v, w = forward(left, right)
        self.x, self.y, self.theta = integrate(
            self.x, self.y, self.theta, v, w, dt)
        if self.odom is None:
            return
        q = self.odom.orientation
        self.get_logger().info(
            f'ours: x={self.x:5.2f} y={self.y:5.2f} '
            f'yaw={math.degrees(self.theta):6.1f}   '
            f'/odom: x={self.odom.position.x:5.2f} y={self.odom.position.y:5.2f} '
            f'yaw={math.degrees(yaw_from_quaternion(q.x, q.y, q.z, q.w)):6.1f}',
            throttle_duration_sec=1.0)


def main(args=None):
    # We handle Ctrl-C ourselves (KeyboardInterrupt), so the node always ends cleanly.
    rclpy.init(args=args, signal_handler_options=SignalHandlerOptions.NO)
    node = WheelOdometry()
    try:
        while rclpy.ok():
            rclpy.spin_once(node, timeout_sec=0.1)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()
