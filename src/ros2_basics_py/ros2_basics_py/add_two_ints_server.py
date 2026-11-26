# ros2_robotics_course — ros2_basics_py/add_two_ints_server.py
# The AddTwoInts server (lesson 8e): serves 'add_two_ints' and returns a + b.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
from course_interfaces.srv import AddTwoInts
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node


class MinimalService(Node):

    def __init__(self):
        super().__init__('add_two_ints_server')
        # A service: service type, service name, callback.
        self.srv = self.create_service(
            AddTwoInts, 'add_two_ints', self.add_two_ints_callback)
        self.get_logger().info('Ready. Waiting for requests ...')

    def add_two_ints_callback(self, request, response):
        # The request holds a and b; we fill the response and return it.
        response.sum = request.a + request.b
        self.get_logger().info('Incoming request: a = %d, b = %d. Sending sum = %d'
                               % (request.a, request.b, response.sum))
        return response


def main(args=None):
    rclpy.init(args=args)
    minimal_service = MinimalService()
    try:
        rclpy.spin(minimal_service)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass  # Ctrl+C: stop without a traceback
    minimal_service.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()
