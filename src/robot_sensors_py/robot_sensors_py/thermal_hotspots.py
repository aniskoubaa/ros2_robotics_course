# ros2_robotics_course — robot_sensors_py/thermal_hotspots.py
# Lesson "Thermal Images: Finding the Hot Spot":
# Find hot spots in a 16-bit thermal image; publish a false-color picture.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 run robot_sensors_py thermal_hotspots --ros-args -p topic:=/thermal/image
#   ros2 run rqt_image_view rqt_image_view /thermal/hotspots
import cv2
import rclpy
from cv_bridge import CvBridge
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from rclpy.signals import SignalHandlerOptions
from sensor_msgs.msg import Image

from robot_sensors_py.thermal_processing import colorize, hot_spots, to_celsius


class ThermalHotspots(Node):

    def __init__(self):
        super().__init__('thermal_hotspots')
        topic = self.declare_parameter('topic', '/thermal/image').value
        self.threshold = self.declare_parameter('threshold', 40.0).value
        self.bridge = CvBridge()
        self.thermal_subscriber = self.create_subscription(
            Image, topic, self.thermal_callback, qos_profile_sensor_data)
        self.image_publisher = self.create_publisher(Image, '/thermal/hotspots', 10)

    def thermal_callback(self, msg):
        if msg.encoding != 'mono16':
            return                                  # no temperatures in mono8
        raw = self.bridge.imgmsg_to_cv2(msg, desired_encoding='passthrough')
        celsius = to_celsius(raw)
        picture = colorize(celsius)
        for temp, cx, cy, area in hot_spots(celsius, self.threshold):
            cv2.circle(picture, (cx, cy), 12, (255, 255, 255), 2)
            cv2.putText(picture, f'{temp:.1f} C', (cx + 14, cy),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        self.image_publisher.publish(self.bridge.cv2_to_imgmsg(picture, encoding='bgr8'))


def main(args=None):
    # We handle Ctrl-C ourselves (KeyboardInterrupt), so the node always ends cleanly.
    rclpy.init(args=args, signal_handler_options=SignalHandlerOptions.NO)
    node = ThermalHotspots()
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
