# ros2_robotics_course — robot_sensors_py/depth_reader.py
# Lesson "Depth Cameras": read a depth image and print the distance at the center pixel,
# for both depth encodings (16UC1 millimeters, 32FC1 meters).
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 run robot_sensors_py depth_reader --ros-args -p topic:=/camera/depth/image_raw
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from rclpy.signals import SignalHandlerOptions
from sensor_msgs.msg import Image

from robot_sensors_py.camera_math import depth_at


class DepthReader(Node):

    def __init__(self):
        super().__init__('depth_reader')
        topic = self.declare_parameter('topic', '/camera/depth/image_raw').value
        self.depth_subscriber = self.create_subscription(
            Image, topic, self.depth_callback, qos_profile_sensor_data)

    def depth_callback(self, msg):
        row, col = msg.height // 2, msg.width // 2
        z = depth_at(msg.data, msg.step, row, col,
                     msg.encoding, msg.is_bigendian)
        if z is None:
            text = 'no measurement'   # 0 or NaN: not "0 m"
        else:
            text = f'{z:.2f} m'
        self.get_logger().info(
            f'{msg.encoding}  center: {text}',
            throttle_duration_sec=1.0)


def main(args=None):
    # We handle Ctrl-C ourselves (KeyboardInterrupt), so the node always ends cleanly.
    rclpy.init(args=args, signal_handler_options=SignalHandlerOptions.NO)
    node = DepthReader()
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
