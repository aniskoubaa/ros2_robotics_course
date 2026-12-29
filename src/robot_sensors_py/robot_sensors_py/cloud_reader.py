# ros2_robotics_course — robot_sensors_py/cloud_reader.py
# Lesson "LiDAR and Point Clouds":
# Read a PointCloud2 and print its size, its valid points and the closest point.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 run robot_sensors_py cloud_reader --ros-args -p topic:=/camera/points
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from rclpy.signals import SignalHandlerOptions
from sensor_msgs.msg import PointCloud2
from sensor_msgs_py import point_cloud2

from robot_sensors_py.cloud_math import closest_point


class CloudReader(Node):

    def __init__(self):
        super().__init__('cloud_reader')
        topic = self.declare_parameter('topic', '/camera/points').value
        self.cloud_subscriber = self.create_subscription(
            PointCloud2, topic, self.cloud_callback, qos_profile_sensor_data)

    def cloud_callback(self, msg):
        xyz = point_cloud2.read_points_numpy(
            msg, field_names=('x', 'y', 'z'), skip_nans=True)
        point, dist = closest_point(xyz)
        self.get_logger().info(
            f'{msg.height}x{msg.width} dense={msg.is_dense} '
            f'{len(xyz)} valid, closest {dist:.2f} m',
            throttle_duration_sec=1.0)


def main(args=None):
    # We handle Ctrl-C ourselves (KeyboardInterrupt), so the node always ends cleanly.
    rclpy.init(args=args, signal_handler_options=SignalHandlerOptions.NO)
    node = CloudReader()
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
