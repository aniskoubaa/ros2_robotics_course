"""Find the nearest object with the laser scanner."""
import math

import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import LaserScan
from visualization_msgs.msg import Marker


def nearest_beam(scan):
    """Return the number of the shortest beam."""
    best = None
    for i, distance in enumerate(scan.ranges):
        if scan.range_min <= distance <= scan.range_max:
            if best is None or distance < scan.ranges[best]:
                best = i
    return best


def beam_angle(scan, i):
    """Return the direction of beam i, in radians."""
    return scan.angle_min + i * scan.angle_increment


def to_point(angle, distance):
    """Change a direction and a distance into x and y."""
    return distance * math.cos(angle), distance * math.sin(angle)


class Nearest(Node):

    def __init__(self):
        super().__init__('nearest')
        self.publisher = self.create_publisher(Marker, 'nearest', 10)
        self.create_subscription(
            LaserScan, 'scan', self.on_scan, qos_profile_sensor_data)

    def on_scan(self, scan):
        i = nearest_beam(scan)
        if i is None:
            return
        x, y = to_point(beam_angle(scan, i), scan.ranges[i])
        print(f'beam {i}   {scan.ranges[i]:.2f} m   x {x:.2f}   y {y:.2f}')
        self.show(scan, x, y)

    def show(self, scan, x, y):
        """Draw a red ball at the point."""
        ball = Marker()
        ball.header = scan.header
        ball.type = Marker.SPHERE
        ball.pose.position.x = x
        ball.pose.position.y = y
        ball.scale.x = ball.scale.y = ball.scale.z = 0.15
        ball.color.r = ball.color.a = 1.0
        self.publisher.publish(ball)


def main():
    rclpy.init()
    rclpy.spin(Nearest())
