# ros2_robotics_course — tf2_examples_py/point_listener.py
# Ask TF2 where a point seen by the robot is in the map (lesson 1a).
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
"""
A TF2 listener.

    ros2 run tf2_examples_py dynamic_broadcaster     # terminal 1
    ros2 run tf2_examples_py point_listener          # terminal 2

Once per second the node asks TF2 for the transform map <- base_link, moves the
point (1.5, 0.5) of base_link into the map, and prints the answer next to the
same computation done by hand. With the robot at (2, 1) facing 90 degrees both
give (1.50, 2.50).
"""

from geometry_msgs.msg import PointStamped
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.time import Time
from tf2_examples_py.frames import quaternion_to_yaw, transform_point_2d
from tf2_geometry_msgs import do_transform_point
from tf2_ros import TransformException
from tf2_ros.buffer import Buffer
from tf2_ros.transform_listener import TransformListener


class PointInMap(Node):

    def __init__(self):
        super().__init__('point_listener')
        self.point_x = self.declare_parameter('point_x', 1.5).value
        self.point_y = self.declare_parameter('point_y', 0.5).value
        # The buffer stores every transform it hears; the listener fills it.
        self.buffer = Buffer()
        self.listener = TransformListener(self.buffer, self)
        self.timer = self.create_timer(1.0, self.locate_point)

    def locate_point(self):
        try:
            # Time() means: the latest transform you have.
            tf = self.buffer.lookup_transform('map', 'base_link', Time())
        except TransformException as error:
            self.get_logger().info(f'waiting for map <- base_link: {error}')
            return

        # 1. Let TF2 do it.
        p = PointStamped()
        p.header.frame_id = 'base_link'
        p.point.x = float(self.point_x)
        p.point.y = float(self.point_y)
        p_map = do_transform_point(p, tf)

        # 2. Do it by hand: rotate by the yaw, then add the translation.
        t = tf.transform.translation
        q = tf.transform.rotation
        yaw = quaternion_to_yaw(q.x, q.y, q.z, q.w)
        hand_x, hand_y = transform_point_2d((self.point_x, self.point_y), (t.x, t.y), yaw)

        self.get_logger().info(
            f'point ({self.point_x:.2f}, {self.point_y:.2f}) in base_link is '
            f'({p_map.point.x:.2f}, {p_map.point.y:.2f}) in map, '
            f'by hand ({hand_x:.2f}, {hand_y:.2f})')


def main(args=None):
    rclpy.init(args=args)
    node = PointInMap()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
