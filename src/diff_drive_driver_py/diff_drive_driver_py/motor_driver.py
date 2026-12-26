# ros2_robotics_course — diff_drive_driver_py/motor_driver.py
# A ROS 2 driver for one motor: a wheel speed comes in on a topic,
# and goes out on the serial port, 20 times per second.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 run diff_drive_driver_py sim_board          (no hardware? a simulated board)
#   ros2 run diff_drive_driver_py motor_driver --ros-args -p port:=/tmp/motor_board
#   ros2 topic pub -r 10 /wheel_speed std_msgs/msg/Float64 "{data: 10.0}"
import time

import rclpy
from rclpy.node import Node
from rclpy.signals import SignalHandlerOptions
from std_msgs.msg import Float64
import serial

from diff_drive_driver_py.protocol import encode_speeds

TIME_LIMIT = 0.5       # s: an older command is not used


class MotorDriver(Node):

    def __init__(self):
        super().__init__('motor_driver')
        port = self.declare_parameter('port', '/dev/ttyACM0').value
        self.board = serial.Serial(port, 115200, timeout=0)
        self.speed = 0.0
        self.last_time = 0.0
        self.create_subscription(Float64, '/wheel_speed', self.speed_callback, 10)
        self.create_timer(0.05, self.send)

    def speed_callback(self, msg):
        self.speed = msg.data
        self.last_time = time.monotonic()

    def send(self):
        age = time.monotonic() - self.last_time
        if age > TIME_LIMIT:
            self.speed = 0.0
        self.board.write(encode_speeds(self.speed))

    def stop(self):
        self.board.write(encode_speeds(0.0))
        self.board.close()


def main(args=None):
    # We handle Ctrl-C ourselves (KeyboardInterrupt), so the motor always stops.
    rclpy.init(args=args, signal_handler_options=SignalHandlerOptions.NO)
    node = MotorDriver()
    try:
        while rclpy.ok():
            rclpy.spin_once(node, timeout_sec=0.1)
    except KeyboardInterrupt:
        pass
    node.stop()
    node.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()
