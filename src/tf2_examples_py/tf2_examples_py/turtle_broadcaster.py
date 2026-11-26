# ros2_robotics_course — tf2_examples_py/turtle_broadcaster.py
# Turn the pose of a turtle into a TF frame: world -> turtle1 (lesson 1b).
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
"""
A dynamic broadcaster fed by a topic.

    ros2 run turtlesim turtlesim_node
    ros2 run tf2_examples_py turtle_broadcaster --ros-args -p turtle:=turtle1
    ros2 run tf2_ros tf2_echo world turtle1

Every message on /turtle1/pose becomes one transform world -> turtle1 on /tf.
"""

from geometry_msgs.msg import TransformStamped
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from tf2_examples_py.frames import yaw_to_quaternion
from tf2_ros import TransformBroadcaster
from turtlesim.msg import Pose


class TurtleFrameBroadcaster(Node):

    def __init__(self):
        super().__init__('turtle_broadcaster')
        self.turtle = self.declare_parameter('turtle', 'turtle1').value
        self.broadcaster = TransformBroadcaster(self)
        self.subscription = self.create_subscription(
            Pose, f'/{self.turtle}/pose', self.pose_callback, 10)

    def pose_callback(self, pose):
        t = TransformStamped()
        t.header.stamp = self.get_clock().now().to_msg()
        t.header.frame_id = 'world'
        t.child_frame_id = self.turtle
        # turtlesim is flat: x, y and a heading theta.
        t.transform.translation.x = pose.x
        t.transform.translation.y = pose.y
        qx, qy, qz, qw = yaw_to_quaternion(pose.theta)
        t.transform.rotation.x = qx
        t.transform.rotation.y = qy
        t.transform.rotation.z = qz
        t.transform.rotation.w = qw
        self.broadcaster.sendTransform(t)


def main(args=None):
    rclpy.init(args=args)
    node = TurtleFrameBroadcaster()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
