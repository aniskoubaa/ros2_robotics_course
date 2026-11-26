# ros2_robotics_course — ros2_basics_py/talker.py
# The talker (lesson 8a): publishes 'Hello World: <i>' on the topic 'topic'
# (std_msgs/msg/String) every 0.5 s.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from std_msgs.msg import String


class MinimalPublisher(Node):

    def __init__(self):
        super().__init__('minimal_publisher')
        # A publisher: message type, topic name, queue size.
        self.publisher_ = self.create_publisher(String, 'topic', 10)
        # A timer calls timer_callback() every 0.5 s.
        timer_period = 0.5  # seconds
        self.timer = self.create_timer(timer_period, self.timer_callback)
        self.i = 0

    def timer_callback(self):
        msg = String()
        msg.data = 'Hello World: %d' % self.i
        self.publisher_.publish(msg)
        self.get_logger().info('Publishing: "%s"' % msg.data)
        self.i += 1


def main(args=None):
    rclpy.init(args=args)
    minimal_publisher = MinimalPublisher()
    try:
        rclpy.spin(minimal_publisher)  # wait here and run the callbacks
    except (KeyboardInterrupt, ExternalShutdownException):
        pass  # Ctrl+C: stop without a traceback
    minimal_publisher.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()
