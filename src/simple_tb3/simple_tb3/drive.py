"""Drive the TurtleBot3 one meter, and stop."""
import math
import time

from geometry_msgs.msg import TwistStamped
from nav_msgs.msg import Odometry
import rclpy
from rclpy.node import Node


class Driver(Node):

    def __init__(self):
        super().__init__('driver')
        self.place = None
        self.wheels = self.create_publisher(TwistStamped, 'cmd_vel', 10)
        self.create_subscription(Odometry, 'odom', self.on_odom, 10)

    def on_odom(self, msg):
        self.place = msg.pose.pose.position

    def send_speed(self, speed):
        """Send one forward speed, in meters per second."""
        msg = TwistStamped()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.twist.linear.x = speed
        self.wheels.publish(msg)

    def distance_driven(self, start):
        """Return the distance from the start, in meters."""
        return math.hypot(self.place.x - start.x, self.place.y - start.y)

    def drive(self, meters):
        """Drive forward, and stop after this distance."""
        while self.place is None:
            rclpy.spin_once(self)
        start = self.place
        while self.distance_driven(start) < meters:
            self.send_speed(0.15)
            rclpy.spin_once(self)
        self.send_speed(0.0)
        print(f'distance {self.distance_driven(start):.2f} m')
        time.sleep(0.5)


def main():
    rclpy.init()
    driver = Driver()
    driver.drive(1.0)
