"""A turtle that drives a distance and turns an angle."""
import math

from geometry_msgs.msg import Twist
import rclpy
from rclpy.node import Node
from turtlesim.msg import Pose


class Mover(Node):

    def __init__(self):
        super().__init__('mover')
        self.pose = None
        self.create_subscription(Pose, 'turtle1/pose', self.on_pose, 1)
        self.publisher = self.create_publisher(Twist, 'turtle1/cmd_vel', 10)

    def on_pose(self, msg):
        self.pose = msg

    def new_pose(self):
        """Wait for a new pose, and return it."""
        self.pose = None
        while self.pose is None:
            rclpy.spin_once(self)
        return self.pose

    def send(self, forward, turn):
        """Send one velocity."""
        msg = Twist()
        msg.linear.x = forward
        msg.angular.z = turn
        self.publisher.publish(msg)

    def stop(self):
        """Send zero until the turtle stands still."""
        pose = self.new_pose()
        while pose.linear_velocity or pose.angular_velocity:
            self.send(0.0, 0.0)
            pose = self.new_pose()

    def move(self, distance):
        """Drive forward, and stop after this distance in meters."""
        start = self.new_pose()
        moved = 0.0
        while moved < distance:
            self.send(1.0, 0.0)
            pose = self.new_pose()
            moved = math.hypot(pose.x - start.x, pose.y - start.y)
        self.stop()
        print(f'moved {moved:.2f} m')

    def rotate(self, degrees, speed=0.5):
        """Turn left, or right with a negative speed."""
        last = self.new_pose().theta
        turned = 0.0
        while turned < degrees:
            self.send(0.0, speed)
            theta = self.new_pose().theta
            step = math.degrees(theta - last)
            step = (step + 180) % 360 - 180
            turned = turned + abs(step)
            last = theta
        self.stop()
        print(f'turned {turned:.1f} degrees')
