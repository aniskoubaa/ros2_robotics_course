# ros2_robotics_course — robot_dynamics_py/robot_sim.py
# A ROS 2 node that moves the dynamic model: /cmd_vel in, /odom and odom -> base_link out.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 run robot_dynamics_py robot_sim --ros-args -p mass:=40.0
import math
import time

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from geometry_msgs.msg import TransformStamped, TwistStamped
from nav_msgs.msg import Odometry
from tf2_ros import TransformBroadcaster

from robot_dynamics_py.diff_drive_robot import DiffDriveRobot

DT = 0.02              # s: 50 small steps per second
TIME_LIMIT = 0.5       # s: an older command is not used


class RobotSim(Node):

    def __init__(self):
        super().__init__('robot_sim')
        self.robot = DiffDriveRobot(
            mass=self.declare_parameter('mass', 20.0).value,
            inertia=self.declare_parameter('inertia', 1.2).value,
            friction=self.declare_parameter('friction', 10.0).value,
            max_wheel_force=self.declare_parameter('max_wheel_force', 5.0).value)
        self.v, self.w, self.last_time = 0.0, 0.0, 0.0
        self.create_subscription(TwistStamped, '/cmd_vel', self.cmd_callback, 10)
        self.odom_publisher = self.create_publisher(Odometry, '/odom', 10)
        self.tf = TransformBroadcaster(self)
        self.create_timer(DT, self.update)

    def cmd_callback(self, msg):
        self.v = msg.twist.linear.x
        self.w = msg.twist.angular.z
        self.last_time = time.monotonic()

    def update(self):
        if time.monotonic() - self.last_time > TIME_LIMIT:
            self.v, self.w = 0.0, 0.0
        left, right = self.robot.forces_for(self.v, self.w, DT)
        self.robot.step(left, right, DT)
        self.publish()

    def publish(self):
        odom = Odometry()
        odom.header.stamp = self.get_clock().now().to_msg()
        odom.header.frame_id = 'odom'
        odom.child_frame_id = 'base_link'
        odom.pose.pose.position.x = self.robot.x
        odom.pose.pose.position.y = self.robot.y
        odom.pose.pose.orientation.z = math.sin(self.robot.theta / 2.0)
        odom.pose.pose.orientation.w = math.cos(self.robot.theta / 2.0)
        odom.twist.twist.linear.x = self.robot.v
        odom.twist.twist.angular.z = self.robot.w
        self.odom_publisher.publish(odom)

        tf = TransformStamped()
        tf.header = odom.header
        tf.child_frame_id = 'base_link'
        tf.transform.translation.x = self.robot.x
        tf.transform.translation.y = self.robot.y
        tf.transform.rotation = odom.pose.pose.orientation
        self.tf.sendTransform(tf)


def main(args=None):
    rclpy.init(args=args)
    node = RobotSim()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    node.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()
