"""A Kalman filter in one dimension: the wheels and the GPS."""
from geometry_msgs.msg import PoseWithCovarianceStamped
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64

Q = 0.02
R = 0.3


def predict(x, P, move):
    """Move the guess. The doubt grows."""
    return x + move, P + Q


def update(x, P, gps):
    """Pull the guess to the GPS. The doubt shrinks."""
    K = P / (P + R)
    return x + K * (gps - x), (1 - K) * P


class Filter(Node):

    def __init__(self):
        super().__init__('filter')
        self.x = 0.0
        self.P = 0.1
        self.publisher = self.create_publisher(
            PoseWithCovarianceStamped, 'estimate', 10)
        self.create_subscription(Float64, 'wheels', self.on_wheels, 10)
        self.create_subscription(Float64, 'gps', self.on_gps, 10)

    def on_wheels(self, msg):
        self.x, self.P = predict(self.x, self.P, msg.data)
        self.send()

    def on_gps(self, msg):
        self.x, self.P = update(self.x, self.P, msg.data)
        self.send()

    def send(self):
        """Send the guess and its doubt."""
        msg = PoseWithCovarianceStamped()
        msg.pose.pose.position.x = self.x
        msg.pose.covariance[0] = self.P
        self.publisher.publish(msg)


def main():
    rclpy.init()
    rclpy.spin(Filter())
