"""Obstacle avoidance: read the scan, decide, move."""
import time

from geometry_msgs.msg import TwistStamped
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from rclpy.signals import SignalHandlerOptions
from sensor_msgs.msg import LaserScan
from simple_avoider.decision import decide
from simple_avoider.scan_tools import nearest

SPEEDS = {'DRIVE': (0.15, 0.0), 'LEFT': (0.0, 0.8),
          'RIGHT': (0.0, -0.8), 'STOP': (0.0, 0.0)}


class Avoider(Node):

    def __init__(self):
        super().__init__('avoider')
        self.state = 'STOP'
        self.last_scan = 0.0
        self.publisher = self.create_publisher(TwistStamped, 'cmd_vel', 10)
        self.create_subscription(
            LaserScan, 'scan', self.on_scan, qos_profile_sensor_data)
        self.create_timer(0.1, self.check_laser)

    def on_scan(self, scan):
        self.last_scan = time.monotonic()
        front = nearest(scan, -20, 20)
        left = nearest(scan, 20, 60)
        right = nearest(scan, -60, -20)
        self.move(decide(self.state, front, left, right))

    def move(self, state):
        if state != self.state:
            self.get_logger().info(state)
        self.state = state
        msg = TwistStamped()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.twist.linear.x, msg.twist.angular.z = SPEEDS[state]
        self.publisher.publish(msg)

    def check_laser(self):
        if time.monotonic() - self.last_scan > 0.5:
            self.move('STOP')


def main():
    rclpy.init(signal_handler_options=SignalHandlerOptions.NO)
    node = Avoider()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.move('STOP')
        time.sleep(0.2)
