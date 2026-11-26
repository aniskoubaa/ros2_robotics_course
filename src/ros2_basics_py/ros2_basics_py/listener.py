# ros2_robotics_course — ros2_basics_py/listener.py
# The listener (lesson 7b): prints every String received on the topic 'topic'.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from std_msgs.msg import String


class MinimalSubscriber(Node):

    def __init__(self):
        super().__init__('listener')
        # A subscription: message type, topic name, callback, queue size.
        # The type and the topic name must match the publisher's.
        self.subscription = self.create_subscription(
            String,
            'topic',
            self.listener_callback,
            10)

    def listener_callback(self, msg):
        # Called once for every message that arrives.
        self.get_logger().info('I heard: "%s"' % msg.data)


def main(args=None):
    rclpy.init(args=args)
    minimal_subscriber = MinimalSubscriber()
    try:
        rclpy.spin(minimal_subscriber)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass  # Ctrl+C: stop without a traceback
    minimal_subscriber.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()
