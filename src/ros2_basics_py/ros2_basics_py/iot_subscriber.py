# ros2_robotics_course — ros2_basics_py/iot_subscriber.py
# Prints each field of the IoTSensor messages on 'iot_topic' (lesson 7h).
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
from course_interfaces.msg import IoTSensor
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node


class MinimalSubscriber(Node):

    def __init__(self):
        super().__init__('iot_subscriber')
        self.subscription = self.create_subscription(
            IoTSensor,
            'iot_topic',
            self.listener_callback,
            10)

    def listener_callback(self, msg):
        # Every field of the message is a normal Python attribute.
        self.get_logger().info('A new IoT message received:')
        # flush=True: print() is buffered when it does not go to a terminal
        # (ros2 launch, a log file); without it the lines come late.
        print('id:          ', msg.id, flush=True)
        print('name:        ', msg.name, flush=True)
        print('temperature: ', msg.temperature, flush=True)
        print('humidity:    ', msg.humidity, flush=True)
        print('GPS position:', msg.position.x, msg.position.y, '\n', flush=True)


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
