# ros2_robotics_course — ros2_basics_py/add_two_ints_client.py
# The AddTwoInts client (lessons 8e-8f):
#   ros2 run ros2_basics_py add_two_ints_client 3 6
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
# call_async() returns a future at once; spin_until_future_complete() spins
# the node until the response has arrived in the future.
import sys

from course_interfaces.srv import AddTwoInts
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node


class MinimalClientAsync(Node):

    def __init__(self):
        super().__init__('add_two_ints_client')
        self.client = self.create_client(AddTwoInts, 'add_two_ints')
        while not self.client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('service not available, waiting again...')
        self.request = AddTwoInts.Request()

    def send_request(self, a, b):
        self.request.a = a
        self.request.b = b
        self.get_logger().info('Sending request: %d + %d' % (a, b))
        self.future = self.client.call_async(self.request)
        rclpy.spin_until_future_complete(self, self.future)
        return self.future.result()


def main(args=None):
    rclpy.init(args=args)
    argv = rclpy.utilities.remove_ros_args(sys.argv)
    if len(argv) != 3:
        print('usage: ros2 run ros2_basics_py add_two_ints_client A B')
        rclpy.shutdown()
        return
    a, b = int(argv[1]), int(argv[2])
    try:
        minimal_client = MinimalClientAsync()
        response = minimal_client.send_request(a, b)
        minimal_client.get_logger().info(
            'Result of add_two_ints: %d + %d = %d' % (a, b, response.sum))
        minimal_client.destroy_node()
    except (KeyboardInterrupt, ExternalShutdownException):
        pass  # Ctrl+C while waiting for the server: stop without a traceback
    except Exception:
        if rclpy.ok():
            raise  # a real error: show it
        # ROS was shut down (for example by SIGTERM) while waiting: stop quietly
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()
