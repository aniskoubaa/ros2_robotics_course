# ros2_robotics_course — robot_sensors_py/color_filter.py
# Module "Computer Vision": cv_bridge + OpenCV. Find a colored object in the robot camera image.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 launch robot_sensors_py camera_world.launch.py
#   ros2 run robot_sensors_py color_filter
#   ros2 run rqt_image_view rqt_image_view /color_filter/image
#
# Topics:  in  /camera/image_raw          (sensor_msgs/Image, from the robot)
#          out /color_filter/mask         (mono8: white = the color)
#          out /color_filter/image        (bgr8: the camera image with the circle drawn)
import cv2
import rclpy
from rclpy.node import Node
from rclpy.signals import SignalHandlerOptions
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Image
from cv_bridge import CvBridge

from robot_sensors_py.vision import color_mask, largest_blob, where_in_image


class ColorFilter(Node):

    def __init__(self):
        super().__init__('color_filter')
        self.color = self.declare_parameter('color', 'red').value
        self.bridge = CvBridge()          # converts ROS Image <-> OpenCV image
        self.image_subscriber = self.create_subscription(
            Image, '/camera/image_raw', self.image_callback, qos_profile_sensor_data)
        self.mask_publisher = self.create_publisher(Image, '/color_filter/mask', 10)
        self.image_publisher = self.create_publisher(Image, '/color_filter/image', 10)
        self.get_logger().info(f'Looking for {self.color} objects in /camera/image_raw')

    def image_callback(self, msg):
        # 1. ROS image -> OpenCV image (a numpy array, colors in BGR order)
        frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')

        # 2. color filter in HSV, then the largest contour
        mask = color_mask(frame, self.color)
        blob = largest_blob(mask)

        # 3. draw the result and publish both images back to ROS
        if blob is None:
            self.get_logger().info(f'no {self.color} object in view',
                                   throttle_duration_sec=1.0)
        else:
            cv2.circle(frame, blob['center'], blob['radius'], (0, 255, 255), 3)
            cv2.circle(frame, (blob['cx'], blob['cy']), 5, (255, 0, 0), -1)
            side = where_in_image(blob['cx'], frame.shape[1])
            self.get_logger().info(
                f'{self.color} object at pixel ({blob["cx"]}, {blob["cy"]}), '
                f'radius {blob["radius"]} px, on the {side} of the image',
                throttle_duration_sec=1.0)
        self.mask_publisher.publish(self.bridge.cv2_to_imgmsg(mask, encoding='mono8'))
        self.image_publisher.publish(self.bridge.cv2_to_imgmsg(frame, encoding='bgr8'))


def main(args=None):
    # We handle Ctrl-C ourselves (KeyboardInterrupt), so the node always ends cleanly.
    rclpy.init(args=args, signal_handler_options=SignalHandlerOptions.NO)
    node = ColorFilter()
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
