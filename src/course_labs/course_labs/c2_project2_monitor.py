# ros2_robotics_course — course_labs/c2_project2_monitor.py
# Course 2, Project 2: the acceptance test of your robot driver (given, do not change).
# It runs the simulated board, sends commands on /cmd_vel, and compares your topics with the REAL
# motion of the simulated robot.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ./course monitor c2_project2      start it BEFORE your driver
import math
import time

import rclpy
from rclpy.node import Node
from rclpy.signals import SignalHandlerOptions
from geometry_msgs.msg import TwistStamped
from nav_msgs.msg import Odometry
from sensor_msgs.msg import BatteryState, JointState
from tf2_msgs.msg import TFMessage

from course_labs.c2_project2_board import PORT, BoardThread

NAMES = ['wheel_left_joint', 'wheel_right_joint']


def yaw(q):
    return 2.0 * math.atan2(q.z, q.w)


def degrees_between(a, b):
    return abs(math.degrees(math.atan2(math.sin(a - b), math.cos(a - b))))


class Monitor(Node):

    def __init__(self, board):
        super().__init__('c2_project2_monitor')
        self.board = board
        self.odom = self.joints = self.battery = self.tf = None
        self.odom_times = []
        self.results = []
        self.publisher = self.create_publisher(TwistStamped, '/cmd_vel', 10)
        self.create_subscription(Odometry, '/odom', self.odom_callback, 10)
        self.create_subscription(JointState, '/joint_states', self.joint_callback, 10)
        self.create_subscription(BatteryState, '/battery_state', self.battery_callback, 10)
        self.create_subscription(TFMessage, '/tf', self.tf_callback, 10)

    def odom_callback(self, msg):
        self.odom = msg
        self.odom_times.append(time.monotonic())

    def joint_callback(self, msg):
        self.joints = msg

    def battery_callback(self, msg):
        self.battery = msg

    def tf_callback(self, msg):
        for t in msg.transforms:
            if t.header.frame_id == 'odom' and t.child_frame_id == 'base_link':
                self.tf = t.transform

    def drive(self, v, w, seconds):
        """Send the command 20 times per second. None: send nothing."""
        end, next_send = time.monotonic() + seconds, 0.0
        while time.monotonic() < end:
            if v is not None and time.monotonic() >= next_send:
                next_send = time.monotonic() + 0.05
                cmd = TwistStamped()
                cmd.header.stamp = self.get_clock().now().to_msg()
                cmd.twist.linear.x, cmd.twist.angular.z = float(v), float(w)
                self.publisher.publish(cmd)
            rclpy.spin_once(self, timeout_sec=0.01)

    def check(self, name, good, text):
        self.results.append(good)
        print(f'{"PASS" if good else "FAIL"}  {name:<22}{text}', flush=True)

    def wheels(self, name, left, right):
        a, b = self.board.speed
        self.check(name, abs(a - left) < 0.15 and abs(b - right) < 0.15,
                   f'wheels {a:.2f} {b:.2f} rad/s, expected {left:.2f} {right:.2f}')

    def test(self):
        self.drive(0.3, 0.0, 2.0)
        self.wheels('straight, 0.3 m/s', 7.5, 7.5)
        self.drive(0.0, 1.0, 2.0)
        self.wheels('turn left, 1 rad/s', -3.0, 3.0)
        self.drive(1.0, 2.0, 1.5)       # 19 and 31 rad/s: too fast, so both are divided by 31/15
        self.wheels('the limit', 19 * 15 / 31, 15.0)
        self.drive(0.3, 0.0, 1.0)
        self.drive(None, None, 0.3)
        early = self.board.speed[0]
        self.drive(None, None, 1.5)     # no command: the driver must send zero after 0.5 s
        late = max(abs(s) for s in self.board.speed)
        self.check('the time limit', early > 5.0 and late < 0.05,
                   f'without commands: {early:.1f} rad/s after 0.3 s, {late:.1f} after 1.8 s')
        if self.odom is None:
            self.check('/odom', False, 'no message')
        else:
            p, o = self.odom.pose.pose, self.odom
            error = math.hypot(p.position.x - self.board.x, p.position.y - self.board.y)
            angle = degrees_between(yaw(p.orientation), self.board.theta)
            self.check('/odom position', error < 0.05 and angle < 3.0,
                       f'{error:.3f} m and {angle:.1f} deg from the real robot (limits 0.05, 3)')
            t = self.odom_times
            rate = (len(t) - 1) / (t[-1] - t[0]) if len(t) > 1 else 0.0
            frames = o.header.frame_id, o.child_frame_id
            self.check('/odom message', frames == ('odom', 'base_link') and 17 < rate < 23,
                       f'frames {frames[0]}, {frames[1]}, {rate:.0f} messages per second')
        ok = self.tf is not None and self.odom is not None and math.hypot(
            self.tf.translation.x - self.odom.pose.pose.position.x,
            self.tf.translation.y - self.odom.pose.pose.position.y) < 0.01 and degrees_between(
            yaw(self.tf.rotation), yaw(self.odom.pose.pose.orientation)) < 1.0
        self.check('TF odom -> base_link', ok, 'the same position as /odom' if ok else 'missing or wrong')
        j = self.joints
        ok = j is not None and list(j.name) == NAMES and len(j.position) == 2
        worst = max(abs(a - b) for a, b in zip(j.position, self.board.angle)) if ok else 0.0
        self.check('/joint_states', ok and worst < 0.1,
                   f'{worst:.3f} rad from the real wheels (limit 0.1)' if ok else 'missing or wrong names')
        volts = self.battery.voltage if self.battery else 0.0
        self.check('/battery_state', abs(volts - self.board.volts) < 0.01, f'{volts:.2f} V')

    def test_ctrl_c(self):
        print('\nNow stop your driver with Ctrl-C. The robot is driving ...', flush=True)
        end = time.monotonic() + 60.0
        while time.monotonic() < end and time.monotonic() - self.odom_times[-1] < 0.6:
            self.drive(0.2, 0.0, 0.1)
        if time.monotonic() >= end:
            self.check('Ctrl-C', False, 'the driver is still running after 60 s')
            return
        self.drive(None, None, 1.0)
        speed = max(abs(s) for s in self.board.speed)
        self.check('Ctrl-C', speed < 0.05, f'wheels {speed:.1f} rad/s after the end of the driver')


def main(args=None):
    rclpy.init(args=args, signal_handler_options=SignalHandlerOptions.NO)
    thread = BoardThread()
    thread.start()
    node = Monitor(thread.board)
    print(f'simulated board on {PORT}\nmonitor ready: start your driver now', flush=True)
    try:
        while node.odom is None:
            rclpy.spin_once(node, timeout_sec=0.1)
        node.drive(None, None, 1.0)
        print('driver found: the robot moves for about 9 seconds\n', flush=True)
        node.test()
        node.test_ctrl_c()
        good = sum(node.results)
        print(f'\n{good} of {len(node.results)} tests pass')
        print('RESULT: ' + ('PASS' if good == len(node.results) else 'NOT YET'))
    except KeyboardInterrupt:
        print('no /odom yet: is TODO 10 finished?' if node.odom is None else 'stopped')
    thread.close()
    node.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()
