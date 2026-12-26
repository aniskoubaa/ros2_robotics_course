# ros2_robotics_course — my_robot_driver_py/driver.py
# The ROS 2 driver of the robot: /cmd_vel to the board, and the board to /odom, TF, /joint_states
# and /battery_state.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 launch my_robot_driver_py robot.launch.py
import math                             # noqa: F401   you will need them
import time                             # noqa: F401

import rclpy
from rclpy.node import Node
from rclpy.signals import SignalHandlerOptions
from geometry_msgs.msg import TransformStamped, TwistStamped               # noqa: F401
from nav_msgs.msg import Odometry                                          # noqa: F401
from sensor_msgs.msg import BatteryState, JointState                       # noqa: F401
import serial
from tf2_ros import TransformBroadcaster                                   # noqa: F401

from my_robot_driver_py.kinematics import (counter_difference, forward,    # noqa: F401
                                           integrate, inverse, limit_speeds)
from my_robot_driver_py.protocol import decode_answer, encode_command      # noqa: F401

TIME_LIMIT = 0.5                        # s: an older command is not used


class RobotDriver(Node):

    def __init__(self):
        super().__init__('robot_driver')
        port = self.declare_parameter('port', '/tmp/robot_board').value
        self.r = self.declare_parameter('wheel_radius', 0.0).value          # m
        self.L = self.declare_parameter('wheel_distance', 0.0).value        # m
        self.ticks_per_turn = self.declare_parameter('ticks_per_turn', 0).value
        self.max_speed = self.declare_parameter('max_wheel_speed', 0.0).value   # rad/s
        if min(self.r, self.L, self.ticks_per_turn, self.max_speed) <= 0:
            raise SystemExit('Write the numbers of the robot in config/robot.yaml (TODO 8).')
        self.board = serial.Serial(port, 115200, timeout=0)
        self.board.reset_input_buffer()
        self.buffer = b''
        self.v, self.w, self.last_time = 0.0, 0.0, 0.0      # the last command, and its time
        self.x, self.y, self.theta = 0.0, 0.0, 0.0          # the position of the robot
        self.angles = [0.0, 0.0]                            # wheel angles, left and right, rad
        self.last_answer = None                             # (ms, left, right) of the last answer
        # TODO 10: create
        #   - the subscription to /cmd_vel (TwistStamped, self.cmd_callback)
        #   - the publishers of /odom, /joint_states and /battery_state, and a TransformBroadcaster
        #   - a timer of 0.05 s for self.send, and a timer of 0.02 s for self.receive
        self.get_logger().info(f'driver ready on {port}')

    # ------------------------------------------------ from ROS to the board --
    def cmd_callback(self, msg):
        """Keep the new command and its time."""
        # TODO 11

    def send(self):
        """20 times per second: the last command, in the units and signs of the board."""
        # TODO 12: 1. no command for more than TIME_LIMIT: v and w are zero
        #          2. wheel speeds in rad/s, with the limit
        #          3. rad/s -> ticks per second (whole numbers), and the sign of the right motor
        #          4. write the line on self.board

    # ------------------------------------------------ from the board to ROS --
    def receive(self):
        """Read the new bytes, and use each complete line. (given)"""
        self.buffer += self.board.read(1024)
        *lines, self.buffer = self.buffer.split(b'\n')
        for line in lines:
            answer = decode_answer(line.decode(errors='ignore'))
            if answer is not None:
                self.update(*answer)

    def update(self, ms, left, right, volts):
        """One answer of the board: compute the new position, and publish."""
        if self.last_answer is None:            # the first answer: only remember it
            self.last_answer = ms, left, right
            return
        last_ms, last_left, last_right = self.last_answer
        self.last_answer = ms, left, right
        dt = (ms - last_ms) / 1000.0
        if dt <= 0.0:
            return
        # TODO 13: 1. the new ticks of each wheel (counter_difference), and the sign of the right motor
        #          2. add them to self.angles, in radians
        #          3. the two wheel speeds in rad/s, then v and w (forward)
        #          4. the new position (integrate)
        #          5. self.publish(v, w, (left_speed, right_speed), volts)

    def publish(self, v, w, speeds, volts):
        """Publish /odom, the transform odom -> base_link, /joint_states and /battery_state."""
        # TODO 14: use one time stamp for the four messages.
        #   /odom           frames 'odom' and 'base_link', position, orientation, v and w
        #   TF              the same position: 'odom' -> 'base_link'
        #   /joint_states   'wheel_left_joint' and 'wheel_right_joint': position and velocity
        #   /battery_state  voltage

    def stop(self):
        """Called when the driver ends. This board never stops alone."""
        # TODO 15: stop the two motors
        self.board.close()


def main(args=None):
    # We handle Ctrl-C ourselves (KeyboardInterrupt), so that stop() is always called.
    rclpy.init(args=args, signal_handler_options=SignalHandlerOptions.NO)
    node = RobotDriver()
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
