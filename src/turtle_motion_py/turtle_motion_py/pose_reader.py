# ros2_robotics_course — turtle_motion_py/pose_reader.py
# Lesson "Robot Pose and Distance":
# Subscribe to /turtle1/pose and keep the latest pose in a RobotPose.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 run turtle_motion_py pose_reader
import math

import rclpy
from rclpy.node import Node
from rclpy.signals import SignalHandlerOptions
from turtlesim.msg import Pose

from turtle_motion_py.robot_pose import RobotPose, get_distance


class PoseReader(Node):

    def __init__(self):
        super().__init__('pose_reader')
        self.pose = RobotPose()
        self.start = None      # the first pose we receive
        self.pose_subscriber = self.create_subscription(
            Pose, '/turtle1/pose', self.pose_callback, 10)
        # turtlesim publishes about 60 poses per second: print only once per second
        self.timer = self.create_timer(1.0, self.print_pose)

    def pose_callback(self, msg):
        self.pose.set_x(msg.x)
        self.pose.set_y(msg.y)
        self.pose.set_theta(msg.theta)
        if self.start is None:
            self.start = self.pose.copy()

    def print_pose(self):
        if self.start is None:
            self.get_logger().info('waiting for /turtle1/pose ...')
            return
        self.get_logger().info(
            f'x={self.pose.x:.2f}  y={self.pose.y:.2f}  '
            f'theta={math.degrees(self.pose.theta):6.1f} deg  '
            f'distance from start={get_distance(self.start, self.pose):.2f} m')


def main(args=None):
    # We handle Ctrl-C ourselves (KeyboardInterrupt), so the node always ends cleanly.
    rclpy.init(args=args, signal_handler_options=SignalHandlerOptions.NO)
    node = PoseReader()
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
