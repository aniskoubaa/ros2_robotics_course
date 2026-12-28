"""Bug0: go to the goal, and follow the wall of each obstacle."""
import math
import time

from geometry_msgs.msg import TwistStamped
from nav_msgs.msg import Odometry
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from rclpy.signals import SignalHandlerOptions
from sensor_msgs.msg import LaserScan
from simple_bug0.behaviors import follow_wall, go_to_goal, switch
from simple_bug0.measure import nearest, to_goal


class Bug0(Node):

    def __init__(self):
        super().__init__('bug0')
        self.goal = (self.declare_parameter('goal_x', 3.0).value, 0.0)
        self.pose = None
        self.state = 'GO'
        self.publisher = self.create_publisher(TwistStamped, 'cmd_vel', 10)
        self.create_subscription(Odometry, 'odom', self.on_odom, 10)
        self.create_subscription(
            LaserScan, 'scan', self.on_scan, qos_profile_sensor_data)

    def on_odom(self, msg):
        p = msg.pose.pose.position
        q = msg.pose.pose.orientation
        self.pose = (p.x, p.y, 2 * math.atan2(q.z, q.w))

    def on_scan(self, scan):
        if self.pose is None:
            return
        distance, angle = to_goal(self.pose, self.goal)
        front = nearest(scan, 0, 20)
        right = nearest(scan, -60, 20)
        view = nearest(scan, angle, 20)
        state = switch(self.state, distance, view)
        if state != self.state:
            x, y, _ = self.pose
            self.get_logger().info(f'{state} at ({x:.2f}, {y:.2f})')
        self.state = state
        if state == 'GO':
            self.move(*go_to_goal(angle))
        elif state == 'FOLLOW':
            self.move(*follow_wall(front, right))
        else:
            self.move(0.0, 0.0)

    def move(self, forward, turn):
        msg = TwistStamped()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.twist.linear.x = forward
        msg.twist.angular.z = turn
        self.publisher.publish(msg)


def main():
    rclpy.init(signal_handler_options=SignalHandlerOptions.NO)
    node = Bug0()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.move(0.0, 0.0)
        time.sleep(0.2)
