# ros2_robotics_course — robot_sensors_py/thermal_reader.py
# Lesson "Thermal Cameras": read a 16-bit thermal image and print the hottest spot in Celsius.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 run robot_sensors_py thermal_reader --ros-args -p topic:=/thermal/image
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from rclpy.signals import SignalHandlerOptions
from sensor_msgs.msg import Image

from robot_sensors_py.camera_math import hottest_pixel, thermal_to_celsius


class ThermalReader(Node):

    def __init__(self):
        super().__init__('thermal_reader')
        topic = self.declare_parameter('topic', '/thermal/image').value
        self.resolution = self.declare_parameter('resolution', 0.01).value
        self.thermal_subscriber = self.create_subscription(
            Image, topic, self.thermal_callback, qos_profile_sensor_data)

    def thermal_callback(self, msg):
        if msg.encoding != 'mono16':
            return                    # mono8 is a picture, not temperatures
        value, row, col = hottest_pixel(msg.data, msg.width, msg.height,
                                        msg.step, msg.is_bigendian)
        celsius = thermal_to_celsius(value, self.resolution)
        self.get_logger().info(
            f'hottest spot: {celsius:.1f} C at pixel ({row}, {col})',
            throttle_duration_sec=1.0)


def main(args=None):
    # We handle Ctrl-C ourselves (KeyboardInterrupt), so the node always ends cleanly.
    rclpy.init(args=args, signal_handler_options=SignalHandlerOptions.NO)
    node = ThermalReader()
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
