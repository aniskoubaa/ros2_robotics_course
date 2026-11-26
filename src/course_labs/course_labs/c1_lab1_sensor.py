# ros2_robotics_course — course_labs/c1_lab1_sensor.py
# Course 1 lab, part A: a sensor node that publishes IoTSensor readings.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 run course_labs c1_lab1_sensor
# Publishes on /lab/readings (course_interfaces/msg/IoTSensor), 2 times per second.
# You complete ONE function: make_reading() (TODO 1). Read the lab sheet:
#   labs/c1_lab1_talking_nodes.md
import math

from course_interfaces.msg import IoTSensor
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node

SENSOR_ID = 7
SENSOR_NAME = 'LAB01'
HUMIDITY = 40.0          # percent; this sensor only measures temperature well
LATITUDE = 24.658985
LONGITUDE = 46.27845


def temperature_at(t):
    """Return the room temperature (deg C) t seconds after the start.

    Given, do not change: the room warms and cools between 16 and 28 deg C,
    one full cycle every 20 seconds.
    """
    return 22.0 + 6.0 * math.sin(2.0 * math.pi * t / 20.0)


def make_reading(t):
    """Return an IoTSensor message for time t (seconds).

    id = SENSOR_ID, name = SENSOR_NAME, temperature = temperature_at(t),
    humidity = HUMIDITY, position.x = LATITUDE, position.y = LONGITUDE,
    position.z = 0.0.
    """
    # TODO 1 (about 8 lines): create an IoTSensor() and fill every field.
    raise NotImplementedError('TODO 1: make_reading()')


class LabSensor(Node):

    def __init__(self):
        super().__init__('lab_sensor')
        self.publisher_ = self.create_publisher(IoTSensor, '/lab/readings', 10)
        self.timer = self.create_timer(0.5, self.timer_callback)   # 2 Hz
        self.start = self.get_clock().now()

    def timer_callback(self):
        t = (self.get_clock().now() - self.start).nanoseconds / 1e9
        msg = make_reading(t)
        self.publisher_.publish(msg)
        self.get_logger().info('%s: %.2f C' % (msg.name, msg.temperature))


def main(args=None):
    rclpy.init(args=args)
    node = LabSensor()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    node.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()
