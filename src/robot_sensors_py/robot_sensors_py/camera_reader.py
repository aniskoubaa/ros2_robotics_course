# ros2_robotics_course — robot_sensors_py/camera_reader.py
# Lesson "RGB Cameras": read /camera/image_raw and /camera/camera_info without OpenCV:
# image size, encoding, step, the bytes of the center pixel, and fx, cx.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 launch robot_sensors_py camera_world.launch.py
#   ros2 run robot_sensors_py camera_reader
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from rclpy.signals import SignalHandlerOptions
from sensor_msgs.msg import CameraInfo, Image

from robot_sensors_py.camera_math import pixel_offset


class CameraReader(Node):

    def __init__(self):
        super().__init__('camera_reader')
        self.fx = None                    # unknown until CameraInfo arrives
        self.info_subscriber = self.create_subscription(
            CameraInfo, '/camera/camera_info', self.info_callback, 10)
        self.image_subscriber = self.create_subscription(
            Image, '/camera/image_raw', self.image_callback,
            qos_profile_sensor_data)

    def info_callback(self, msg):
        # K = [fx 0 cx; 0 fy cy; 0 0 1], stored row by row in k[0..8]
        self.fx, self.cx = msg.k[0], msg.k[2]

    def image_callback(self, msg):
        bpp = msg.step // msg.width       # bytes per pixel: 3 for rgb8
        row, col = msg.height // 2, msg.width // 2
        i = pixel_offset(row, col, msg.step, bpp)
        center = list(msg.data[i:i + bpp])
        self.get_logger().info(
            f'{msg.width}x{msg.height} {msg.encoding} '
            f'step={msg.step}  center={center}  '
            f'fx={self.fx}', throttle_duration_sec=1.0)


def main(args=None):
    # We handle Ctrl-C ourselves (KeyboardInterrupt), so the node always ends cleanly.
    rclpy.init(args=args, signal_handler_options=SignalHandlerOptions.NO)
    node = CameraReader()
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
