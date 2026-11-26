# ros2_robotics_course — ros2_basics_py/rectangle_client.py
# The RectangleArea client (lesson 8g, do it yourself):
#   ros2 run ros2_basics_py rectangle_client 3 4
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
import sys

from course_interfaces.srv import RectangleArea
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node


class RectangleAreaClient(Node):

    def __init__(self):
        super().__init__('rectangle_area_client')
        self.client = self.create_client(RectangleArea, 'rectangle_area')
        while not self.client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('service not available, waiting again...')

    def send_request(self, width, length):
        request = RectangleArea.Request()
        request.width = width
        request.length = length
        future = self.client.call_async(request)
        rclpy.spin_until_future_complete(self, future)
        return future.result()


def main(args=None):
    rclpy.init(args=args)
    argv = rclpy.utilities.remove_ros_args(sys.argv)
    if len(argv) != 3:
        print('usage: ros2 run ros2_basics_py rectangle_client WIDTH LENGTH')
        rclpy.shutdown()
        return
    width, length = float(argv[1]), float(argv[2])
    try:
        node = RectangleAreaClient()
        response = node.send_request(width, length)
        node.get_logger().info(
            'Area of %.2f x %.2f = %.2f' % (width, length, response.area))
        node.destroy_node()
    except (KeyboardInterrupt, ExternalShutdownException):
        pass  # Ctrl+C while waiting for the server: stop without a traceback
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()
