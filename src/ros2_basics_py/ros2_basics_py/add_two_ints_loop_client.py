# ros2_robotics_course — ros2_basics_py/add_two_ints_loop_client.py
# A client that checks the future in its own loop (lesson 8e):
#   ros2 run ros2_basics_py add_two_ints_loop_client 3 6
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
# spin_once() runs the waiting callbacks once and returns; the loop stops
# as soon as future.done() is True. The loop is where a robot program could
# do other work while it waits.
import sys

from course_interfaces.srv import AddTwoInts
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node


class MinimalClientLoop(Node):

    def __init__(self):
        super().__init__('add_two_ints_loop_client')
        self.cli = self.create_client(AddTwoInts, 'add_two_ints')
        while not self.cli.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('service not available, waiting again...')
        self.req = AddTwoInts.Request()

    def send_request(self, a, b):
        self.req.a = a
        self.req.b = b
        self.future = self.cli.call_async(self.req)


def main(args=None):
    rclpy.init(args=args)
    argv = rclpy.utilities.remove_ros_args(sys.argv)
    if len(argv) != 3:
        print('usage: ros2 run ros2_basics_py add_two_ints_loop_client A B')
        rclpy.shutdown()
        return
    try:
        client = MinimalClientLoop()
        client.send_request(int(argv[1]), int(argv[2]))
        while rclpy.ok():
            rclpy.spin_once(client)
            if client.future.done():  # has the response arrived?
                try:
                    response = client.future.result()
                except Exception as e:
                    client.get_logger().info('Service call failed %r' % (e,))
                else:
                    client.get_logger().info(
                        'Result of add_two_ints: %d + %d = %d'
                        % (client.req.a, client.req.b, response.sum))
                break
        client.destroy_node()
    except (KeyboardInterrupt, ExternalShutdownException):
        pass  # Ctrl+C while waiting: stop without a traceback
    except Exception:
        if rclpy.ok():
            raise  # a real error: show it
        # ROS was shut down (for example by SIGTERM) while waiting: stop quietly
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()
