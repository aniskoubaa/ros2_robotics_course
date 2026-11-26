# ros2_robotics_course — tf2_examples_py/dynamic_broadcaster.py
# Publish a moving frame on /tf: a robot that turns in place in the map (lesson 1a).
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
"""
A dynamic transform: map -> base_link, sent 20 times per second.

    ros2 run tf2_examples_py dynamic_broadcaster
    ros2 run tf2_examples_py dynamic_broadcaster --ros-args -p turn_rate_deg:=20.0

The robot stands at (2, 1) in the map and faces 90 degrees (the worked example
of lesson 1a). With turn_rate_deg > 0 it turns in place. A moving frame must be
sent again and again: when the messages stop, listeners can no longer use it.
"""

import math

from geometry_msgs.msg import TransformStamped
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from tf2_examples_py.frames import yaw_to_quaternion
from tf2_ros import TransformBroadcaster


class RobotPoseBroadcaster(Node):

    def __init__(self):
        super().__init__('robot_pose_broadcaster')
        self.x = self.declare_parameter('x', 2.0).value
        self.y = self.declare_parameter('y', 1.0).value
        self.yaw = math.radians(self.declare_parameter('yaw_deg', 90.0).value)
        self.turn_rate = math.radians(self.declare_parameter('turn_rate_deg', 0.0).value)
        self.period = 0.05                   # 20 Hz
        self.broadcaster = TransformBroadcaster(self)
        self.timer = self.create_timer(self.period, self.send_pose)
        self.get_logger().info(
            f'map -> base_link at 20 Hz, robot at ({self.x:.1f}, {self.y:.1f}), '
            f'yaw {math.degrees(self.yaw):.0f} deg')

    def send_pose(self):
        # Turn a little, then keep the angle between -pi and pi.
        self.yaw = math.remainder(self.yaw + self.turn_rate * self.period, 2.0 * math.pi)

        t = TransformStamped()
        t.header.stamp = self.get_clock().now().to_msg()
        t.header.frame_id = 'map'
        t.child_frame_id = 'base_link'
        t.transform.translation.x = self.x
        t.transform.translation.y = self.y
        qx, qy, qz, qw = yaw_to_quaternion(self.yaw)
        t.transform.rotation.x = qx
        t.transform.rotation.y = qy
        t.transform.rotation.z = qz
        t.transform.rotation.w = qw
        self.broadcaster.sendTransform(t)


def main(args=None):
    rclpy.init(args=args)
    node = RobotPoseBroadcaster()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
