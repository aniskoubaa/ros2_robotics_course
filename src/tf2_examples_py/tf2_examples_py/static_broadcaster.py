# ros2_robotics_course — tf2_examples_py/static_broadcaster.py
# Publish one static transform: a laser bolted on the robot (lesson 1c).
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
"""
A static transform from code: the same job as `static_transform_publisher`.

    ros2 run tf2_examples_py static_broadcaster
    ros2 run tf2_examples_py static_broadcaster --ros-args -p x:=0.1 -p yaw_deg:=90.0
    ros2 run tf2_ros tf2_echo base_link laser          # check it

A sensor bolted on the robot never moves, so its transform is sent once on
/tf_static. The topic keeps the last message, so a listener that starts later
still receives it.
"""

import math

from geometry_msgs.msg import TransformStamped
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from tf2_examples_py.frames import rpy_to_quaternion
from tf2_ros.static_transform_broadcaster import StaticTransformBroadcaster


class StaticFramePublisher(Node):

    def __init__(self):
        super().__init__('static_frame_publisher')
        # Where is the child frame, seen from the parent frame?
        parent = self.declare_parameter('parent', 'base_link').value
        child = self.declare_parameter('child', 'laser').value
        x = self.declare_parameter('x', 0.1).value
        y = self.declare_parameter('y', 0.0).value
        z = self.declare_parameter('z', 0.2).value
        roll = math.radians(self.declare_parameter('roll_deg', 0.0).value)
        pitch = math.radians(self.declare_parameter('pitch_deg', 0.0).value)
        yaw = math.radians(self.declare_parameter('yaw_deg', 0.0).value)

        t = TransformStamped()
        t.header.stamp = self.get_clock().now().to_msg()
        t.header.frame_id = parent           # the frame we measure in
        t.child_frame_id = child             # the frame we place
        t.transform.translation.x = float(x)
        t.transform.translation.y = float(y)
        t.transform.translation.z = float(z)
        qx, qy, qz, qw = rpy_to_quaternion(roll, pitch, yaw)
        t.transform.rotation.x = qx
        t.transform.rotation.y = qy
        t.transform.rotation.z = qz
        t.transform.rotation.w = qw

        # Send it once. /tf_static keeps it for late listeners.
        self.broadcaster = StaticTransformBroadcaster(self)
        self.broadcaster.sendTransform(t)
        self.get_logger().info(
            f'{parent} -> {child}: xyz ({x:.2f}, {y:.2f}, {z:.2f}) '
            f'yaw {math.degrees(yaw):.1f} deg, quaternion '
            f'({qx:.3f}, {qy:.3f}, {qz:.3f}, {qw:.3f})')


def main(args=None):
    rclpy.init(args=args)
    node = StaticFramePublisher()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
