"""Find the smallest distance of a whole drive."""
import math

import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import LaserScan
from simple_nearest.nearest import nearest_beam


class Smallest(Node):

    def __init__(self):
        super().__init__('smallest')
        self.smallest = math.inf
        self.create_subscription(
            LaserScan, 'scan', self.on_scan, qos_profile_sensor_data)

    def on_scan(self, scan):
        i = nearest_beam(scan)
        if i is None:
            return
        self.smallest = min(self.smallest, scan.ranges[i])
        print(f'now {scan.ranges[i]:.3f} m   smallest {self.smallest:.3f} m')


def main():
    rclpy.init()
    rclpy.spin(Smallest())
