"""Turn the TurtleBot3 with the gyroscope of the IMU."""
import math

from geometry_msgs.msg import TwistStamped
from nav_msgs.msg import Odometry
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Imu

REST_ERROR = 3.0


class Turner(Node):

    def __init__(self):
        super().__init__('turner')
        self.imu = None
        self.angle = 0.0
        self.offset = 0.0
        self.heading = None
        self.publisher = self.create_publisher(TwistStamped, 'cmd_vel', 10)
        self.create_subscription(
            Imu, 'imu', self.on_imu, qos_profile_sensor_data)
        self.create_subscription(Odometry, 'odom', self.on_odom, 10)

    def on_imu(self, msg):
        self.imu = msg
        self.time = msg.header.stamp.sec + msg.header.stamp.nanosec / 1e9

    def on_odom(self, msg):
        q = msg.pose.pose.orientation
        self.heading = math.degrees(2 * math.atan2(q.z, q.w))

    def turn_rate(self):
        """Wait for a new message, and return degrees per second."""
        self.imu = None
        while self.imu is None or self.heading is None:
            rclpy.spin_once(self)
        rate = math.degrees(self.imu.angular_velocity.z)
        return rate + REST_ERROR - self.offset

    def send(self, speed):
        """Send one turn speed, in radians per second."""
        msg = TwistStamped()
        msg.twist.angular.z = speed
        self.publisher.publish(msg)

    def stop(self):
        """Send zero, and read until the robot stands still."""
        self.send(0.0)
        for _ in range(100):
            self.add_step()

    def add_step(self):
        """Add one small step: the turn rate times the time."""
        before = self.time
        rate = self.turn_rate()
        self.angle = self.angle + rate * (self.time - before)

    def turn(self, degrees):
        """Turn left, and stop after this angle."""
        self.turn_rate()
        start = self.heading
        self.angle = 0.0
        while self.angle < degrees:
            self.send(0.3)
            self.add_step()
        self.stop()
        turned = (self.heading - start) % 360
        print(f'IMU {self.angle:.1f}   odometry {turned:.1f}')

    def measure_offset(self):
        """Stand still, and take the mean of 400 turn rates."""
        rates = [self.turn_rate() for _ in range(400)]
        self.offset = sum(rates) / len(rates)
        print(f'offset {self.offset:.2f} degrees per second')


def main():
    rclpy.init()
    turner = Turner()
    turner.measure_offset()
    turner.turn(90)
