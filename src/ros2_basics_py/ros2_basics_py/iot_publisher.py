# ros2_robotics_course — ros2_basics_py/iot_publisher.py
# Publishes one IoTSensor reading per second on 'iot_topic' (lesson 7h).
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
# Two fixes against the original slide code:
#  - position.x was set twice; the second line is position.z (the MISTAKE
#    frame of lesson 7h);
#  - random.randrange(10.0, 15.0, 1.0) raises TypeError on Python 3.12;
#    the integer form randrange(10, 15) draws the same numbers.
import random

from course_interfaces.msg import IoTSensor   # our custom message
from geometry_msgs.msg import Point
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node


def random_temperature():
    """Return a whole-number temperature from 10 to 14 degrees, as a float."""
    return float(random.randrange(10, 15))


def random_humidity():
    """Return a whole-number humidity from 20 to 49 percent, as a float."""
    return float(random.randrange(20, 50))


class MinimalPublisher(Node):

    def __init__(self):
        super().__init__('iot_publisher')
        self.publisher_ = self.create_publisher(IoTSensor, 'iot_topic', 10)
        timer_period = 1.0  # seconds
        self.timer = self.create_timer(timer_period, self.timer_callback)
        # The fixed part of every reading: who the sensor is and where it is.
        self.id = 1
        self.name = 'HUMTEMP01'
        self.position = Point()
        self.position.x = 24.658985   # latitude
        self.position.y = 46.27845    # longitude
        self.position.z = 0.0         # altitude

    def make_message(self):
        msg = IoTSensor()
        msg.id = self.id
        msg.name = self.name
        msg.position = self.position
        msg.temperature = random_temperature()
        msg.humidity = random_humidity()
        return msg

    def timer_callback(self):
        msg = self.make_message()
        self.publisher_.publish(msg)
        self.get_logger().info('Publishing: %s: %.1f C, %.1f %%' % (
            msg.name, msg.temperature, msg.humidity))


def main(args=None):
    rclpy.init(args=args)
    minimal_publisher = MinimalPublisher()
    try:
        rclpy.spin(minimal_publisher)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass  # Ctrl+C: stop without a traceback
    minimal_publisher.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()
