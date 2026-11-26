# ros2_robotics_course — ros2_basics_py/rectangle_server.py
# The RectangleArea server on 'rectangle_area' (lesson 9g, do it yourself).
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
# A negative side is not a rectangle: the server logs a warning and returns
# area = -1.0, so the client can tell a bad request from a real area.
from course_interfaces.srv import RectangleArea
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from ros2_basics_py.rectangle_area import rectangle_area


class RectangleAreaServer(Node):

    def __init__(self):
        super().__init__('rectangle_area_server')
        self.srv = self.create_service(
            RectangleArea, 'rectangle_area', self.area_callback)
        self.get_logger().info('Ready to compute rectangle areas.')

    def area_callback(self, request, response):
        try:
            response.area = rectangle_area(request.width, request.length)
        except ValueError as e:
            self.get_logger().warn(str(e))
            response.area = -1.0
            return response
        self.get_logger().info('width %.2f x length %.2f = area %.2f' % (
            request.width, request.length, response.area))
        return response


def main(args=None):
    rclpy.init(args=args)
    node = RectangleAreaServer()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass  # Ctrl+C: stop without a traceback
    node.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()
