# ros2_robotics_course — course_labs/c1_lab1_stats.py
# Course 1 lab, part B: a node that listens to the sensor, keeps statistics,
# raises an alarm above a temperature limit, and answers a service.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 run course_labs c1_lab1_stats --ros-args -p limit:=25.0
#   ros2 service call /lab/stats course_interfaces/srv/SensorStats
# You complete TWO functions: update_stats() (TODO 2) and fill_response()
# (TODO 3). Read the lab sheet: labs/c1_lab1_talking_nodes.md
from course_interfaces.msg import IoTSensor
from course_interfaces.srv import SensorStats
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node


def new_stats():
    """Return the statistics before any reading: a plain dictionary."""
    return {'count': 0, 'total': 0.0, 'max': None, 'alarms': 0}


def update_stats(stats, temperature, limit):
    """Add one temperature reading to stats and return stats.

    count goes up by 1; total adds the temperature; max keeps the highest
    temperature seen (it is None before the first reading); alarms goes up
    by 1 when temperature is strictly above limit.
    """
    # TODO 2 (about 7 lines)
    raise NotImplementedError('TODO 2: update_stats()')


def fill_response(stats, response):
    """Copy stats into a SensorStats response and return it.

    mean_temperature = total / count. With no reading yet, count is 0:
    return mean_temperature = 0.0 and max_temperature = 0.0 (never divide
    by zero, never send None).
    """
    # TODO 3 (about 8 lines)
    raise NotImplementedError('TODO 3: fill_response()')


class LabStats(Node):

    def __init__(self):
        super().__init__('lab_stats')
        # The alarm limit is a parameter, so a launch file can set it.
        self.declare_parameter('limit', 27.0)
        self.stats = new_stats()
        self.subscription = self.create_subscription(
            IoTSensor, '/lab/readings', self.reading_callback, 10)
        self.srv = self.create_service(
            SensorStats, '/lab/stats', self.stats_callback)

    def reading_callback(self, msg):
        limit = self.get_parameter('limit').value
        alarms_before = self.stats['alarms']
        update_stats(self.stats, msg.temperature, limit)
        if self.stats['alarms'] > alarms_before:
            self.get_logger().warn('ALARM: %.2f C is above %.1f C' % (msg.temperature, limit))

    def stats_callback(self, request, response):
        return fill_response(self.stats, response)


def main(args=None):
    rclpy.init(args=args)
    node = LabStats()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    node.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()
