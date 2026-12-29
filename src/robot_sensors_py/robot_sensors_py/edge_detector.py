# ros2_robotics_course — robot_sensors_py/edge_detector.py
# Lesson "Edges and Circles":
# Subscribe to the camera, publish its Canny edges and the circles it finds.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 launch robot_sensors_py camera_world.launch.py
#   ros2 run robot_sensors_py edge_detector
#   ros2 run rqt_image_view rqt_image_view /edges/image
import cv2
import rclpy
from cv_bridge import CvBridge
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from rclpy.signals import SignalHandlerOptions
from sensor_msgs.msg import Image

from robot_sensors_py.image_filters import edges, find_circles


class EdgeDetector(Node):

    def __init__(self):
        super().__init__('edge_detector')
        self.low = self.declare_parameter('low', 50).value
        self.high = self.declare_parameter('high', 150).value
        self.bridge = CvBridge()
        self.image_subscriber = self.create_subscription(
            Image, '/camera/image_raw', self.image_callback, qos_profile_sensor_data)
        self.edge_publisher = self.create_publisher(Image, '/edges/image', 10)
        self.circle_publisher = self.create_publisher(Image, '/edges/circles', 10)

    def image_callback(self, msg):
        frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        edge_img = edges(frame, self.low, self.high)
        for x, y, r in find_circles(frame):
            cv2.circle(frame, (x, y), r, (0, 255, 255), 2)
        self.edge_publisher.publish(self.bridge.cv2_to_imgmsg(edge_img, encoding='mono8'))
        self.circle_publisher.publish(self.bridge.cv2_to_imgmsg(frame, encoding='bgr8'))


def main(args=None):
    # We handle Ctrl-C ourselves (KeyboardInterrupt), so the node always ends cleanly.
    rclpy.init(args=args, signal_handler_options=SignalHandlerOptions.NO)
    node = EdgeDetector()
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
