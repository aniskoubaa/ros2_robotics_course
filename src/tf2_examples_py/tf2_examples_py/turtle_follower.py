# ros2_robotics_course — tf2_examples_py/turtle_follower.py
# A second turtle follows the first one, using only TF2 (lesson 1b).
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
"""
A TF2 listener that drives a robot.

    ros2 launch tf2_examples_py turtle_follow.launch.py

The node spawns turtle2, then 10 times per second asks TF2:
"where is turtle1, seen from turtle2?". The answer (x ahead, y to the left)
is all it needs: turn towards the target, drive forward in proportion to the
distance, stop when it is close.
"""

import math

from geometry_msgs.msg import Twist
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.time import Time
from tf2_ros import TransformException
from tf2_ros.buffer import Buffer
from tf2_ros.transform_listener import TransformListener
from turtlesim.srv import Spawn


class TurtleFollower(Node):

    def __init__(self):
        super().__init__('turtle_follower')
        self.target = self.declare_parameter('target', 'turtle1').value
        self.buffer = Buffer()
        self.listener = TransformListener(self.buffer, self)
        self.publisher = self.create_publisher(Twist, '/turtle2/cmd_vel', 10)

        # Ask turtlesim for a second turtle in the lower-left corner.
        self.spawner = self.create_client(Spawn, 'spawn')
        self.spawner.wait_for_service()
        request = Spawn.Request()
        request.x, request.y, request.theta, request.name = 2.0, 2.0, 0.0, 'turtle2'
        self.spawner.call_async(request)

        self.timer = self.create_timer(0.1, self.follow)

    def follow(self):
        try:
            # The pose of the target, measured in the frame of turtle2.
            tf = self.buffer.lookup_transform('turtle2', self.target, Time())
        except TransformException:
            return          # turtle2 or its frame does not exist yet

        dx = tf.transform.translation.x     # ahead of turtle2
        dy = tf.transform.translation.y     # to its left
        distance = math.hypot(dx, dy)

        cmd = Twist()
        if distance > 0.5:                  # close enough: stop
            cmd.angular.z = 4.0 * math.atan2(dy, dx)
            cmd.linear.x = 0.5 * distance
        self.publisher.publish(cmd)


def main(args=None):
    rclpy.init(args=args)
    node = TurtleFollower()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        if rclpy.ok():
            node.publisher.publish(Twist())     # stop turtle2
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
