# ros2_robotics_course — diff_drive_driver_py/diff_drive_driver.py
# A ROS 2 driver for a differential drive robot: /cmd_vel -> two wheel speeds -> the board,
# and encoder ticks -> /joint_states, /odom and the transform odom -> base_link.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 launch diff_drive_driver_py robot.launch.py sim:=true
#   ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -p stamped:=true
import math
import time

import rclpy
from rclpy.node import Node
from rclpy.signals import SignalHandlerOptions
from geometry_msgs.msg import TransformStamped, TwistStamped
from nav_msgs.msg import Odometry
from sensor_msgs.msg import JointState
import serial
from tf2_ros import TransformBroadcaster

from diff_drive_driver_py.protocol import decode_ticks, encode_speeds
from diff_drive_driver_py.wheels import limit_speeds, ticks_to_angle
from robot_sensors_py.diff_drive import forward, integrate, inverse

TIME_LIMIT = 0.5       # s: an older command is not used


class DiffDriveDriver(Node):

    def __init__(self):
        super().__init__('diff_drive_driver')
        port = self.declare_parameter('port', '/dev/ttyACM0').value
        self.r = self.declare_parameter('wheel_radius', 0.05).value
        self.L = self.declare_parameter('wheel_distance', 0.30).value
        self.ticks_per_turn = self.declare_parameter('ticks_per_turn', 1320).value
        self.max_speed = self.declare_parameter('max_wheel_speed', 20.0).value
        self.board = serial.Serial(port, 115200, timeout=0)
        self.board.reset_input_buffer()
        self.v, self.w, self.last_time = 0.0, 0.0, 0.0
        self.x, self.y, self.theta = 0.0, 0.0, 0.0
        self.buffer = b''
        self.last_answer = None
        self.create_subscription(TwistStamped, '/cmd_vel', self.cmd_callback, 10)
        self.odom_publisher = self.create_publisher(Odometry, '/odom', 10)
        self.joint_publisher = self.create_publisher(JointState, '/joint_states', 10)
        self.tf = TransformBroadcaster(self)
        self.create_timer(0.05, self.send)
        self.create_timer(0.02, self.receive)

    def cmd_callback(self, msg):
        self.v = msg.twist.linear.x
        self.w = msg.twist.angular.z
        self.last_time = time.monotonic()

    def send(self):
        if time.monotonic() - self.last_time > TIME_LIMIT:
            self.v, self.w = 0.0, 0.0
        left, right = inverse(self.v, self.w, self.r, self.L)
        left, right = limit_speeds(left, right, self.max_speed)
        self.board.write(encode_speeds(left, right))

    def receive(self):
        self.buffer += self.board.read(1024)
        *lines, self.buffer = self.buffer.split(b'\n')
        for line in lines:
            answer = decode_ticks(line.decode(errors='ignore'))
            if answer is not None and len(answer[1]) == 2:
                self.update(*answer)

    def update(self, ms, ticks):
        if self.last_answer is None:
            self.last_answer = ms, ticks
            return
        last_ms, last_ticks = self.last_answer
        self.last_answer = ms, ticks
        dt = (ms - last_ms) / 1000.0
        if dt <= 0.0:
            return
        left, right = (ticks_to_angle(new - old, self.ticks_per_turn) / dt
                       for new, old in zip(ticks, last_ticks))
        v, w = forward(left, right, self.r, self.L)
        self.x, self.y, self.theta = integrate(self.x, self.y, self.theta, v, w, dt)
        self.publish(ticks, left, right, v, w)

    def publish(self, ticks, left, right, v, w):
        now = self.get_clock().now().to_msg()
        joints = JointState()
        joints.header.stamp = now
        joints.name = ['wheel_left_joint', 'wheel_right_joint']
        joints.position = [ticks_to_angle(n, self.ticks_per_turn) for n in ticks]
        joints.velocity = [left, right]
        self.joint_publisher.publish(joints)

        odom = Odometry()
        odom.header.stamp = now
        odom.header.frame_id = 'odom'
        odom.child_frame_id = 'base_link'
        odom.pose.pose.position.x = self.x
        odom.pose.pose.position.y = self.y
        odom.pose.pose.orientation.z = math.sin(self.theta / 2.0)
        odom.pose.pose.orientation.w = math.cos(self.theta / 2.0)
        odom.twist.twist.linear.x = v
        odom.twist.twist.angular.z = w
        self.odom_publisher.publish(odom)

        tf = TransformStamped()
        tf.header = odom.header
        tf.child_frame_id = 'base_link'
        tf.transform.translation.x = self.x
        tf.transform.translation.y = self.y
        tf.transform.rotation = odom.pose.pose.orientation
        self.tf.sendTransform(tf)

    def stop(self):
        self.board.write(encode_speeds(0.0, 0.0))
        self.board.close()


def main(args=None):
    # We handle Ctrl-C ourselves (KeyboardInterrupt), so the robot always stops.
    rclpy.init(args=args, signal_handler_options=SignalHandlerOptions.NO)
    node = DiffDriveDriver()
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
