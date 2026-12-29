# ros2_robotics_course — turtle_motion_py/drone_altitude.py
# Module "Feedback and PID Control":
# A simulated drone. It listens to /drone/thrust and publishes /drone/altitude.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 run turtle_motion_py drone_altitude
import rclpy
from rclpy.node import Node
from rclpy.signals import SignalHandlerOptions
from std_msgs.msg import Float64

from turtle_motion_py.pid import DroneAltitude


class DroneAltitudeSim(Node):

    DT = 0.01     # the physics runs 100 times per second

    def __init__(self):
        super().__init__('drone_altitude')
        self.drone = DroneAltitude()
        self.thrust = 0.0
        self.thrust_subscriber = self.create_subscription(
            Float64, '/drone/thrust', self.thrust_callback, 10)
        self.altitude_publisher = self.create_publisher(Float64, '/drone/altitude', 10)
        self.timer = self.create_timer(self.DT, self.step)
        self.get_logger().info('Drone on the ground. Waiting for /drone/thrust ...')

    def thrust_callback(self, msg):
        self.thrust = msg.data

    def step(self):
        altitude = Float64()
        altitude.data = self.drone.step(self.thrust, self.DT)
        self.altitude_publisher.publish(altitude)


def main(args=None):
    # We handle Ctrl-C ourselves (KeyboardInterrupt), so the node always ends cleanly.
    rclpy.init(args=args, signal_handler_options=SignalHandlerOptions.NO)
    node = DroneAltitudeSim()
    try:
        # spin in small steps, so Ctrl-C is seen even when no message arrives
        while rclpy.ok():
            rclpy.spin_once(node, timeout_sec=0.1)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()
