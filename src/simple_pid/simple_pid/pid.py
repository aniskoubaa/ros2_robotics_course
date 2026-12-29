"""A PID controller: it holds a drone at 10 meters."""
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64

GOAL = 10.0
DT = 0.02
KP, KI, KD = 4.0, 1.0, 3.0


def limit(thrust):
    """Keep the thrust between 0 and 30 newtons, like the real motors."""
    return max(0.0, min(30.0, thrust))


class Pid(Node):

    def __init__(self):
        super().__init__('pid')
        self.altitude = None
        self.old_error = None
        self.total = 0.0
        self.motors = self.create_publisher(Float64, 'thrust', 10)
        self.create_subscription(Float64, 'altitude', self.on_altitude, 10)
        self.create_timer(DT, self.control)

    def on_altitude(self, msg):
        self.altitude = msg.data

    def control(self):
        if self.altitude is None:
            return
        error = GOAL - self.altitude
        thrust = KP * error + KI * self.add(error) + KD * self.change(error)
        self.motors.publish(Float64(data=limit(thrust)))

    def change(self, error):
        """Return how fast the error changes, in meters per second."""
        old = error if self.old_error is None else self.old_error
        self.old_error = error
        return (error - old) / DT

    def add(self, error):
        """Return the sum of all errors until now."""
        self.total += error * DT
        return self.total


def main():
    rclpy.init()
    rclpy.spin(Pid())
