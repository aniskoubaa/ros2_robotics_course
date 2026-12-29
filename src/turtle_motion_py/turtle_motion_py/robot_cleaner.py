# ros2_robotics_course — turtle_motion_py/robot_cleaner.py
# Module "Moving the Turtle":
# The RoboCleaner. move, rotate, go_to_goal, spiral and grid on turtlesim.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 run turtlesim turtlesim_node
#   ros2 run turtle_motion_py move_rotate
#   ros2 run turtle_motion_py go_to_goal --ros-args -p x:=9.0 -p y:=9.0
#   ros2 run turtle_motion_py spiral
#   ros2 run turtle_motion_py grid --ros-args -p lane:=2.0
#
# This is the corrected version of the code on the slides. What changed:
#   * go_to_goal: the heading error is wrapped into [-pi, pi] (lesson "Go to Goal").
#   * rotate: the angle turned is added up step by step, so it still works
#     when theta jumps from +pi to -pi (lesson "Go to Goal").
#   * spiral: the loop test uses "and": stop at the FIRST margin (lesson "Spiral and Grid Motion").
#   * grid: speeds respect the limits of move() and rotate(), and rotate() gets
#     the angle first, then the speed, as it is declared (lesson "Spiral and Grid Motion").
#   * every method publishes a zero velocity when it ends or on Ctrl-C.
import math
import time

import rclpy
from rclpy.node import Node
from rclpy.signals import SignalHandlerOptions
from geometry_msgs.msg import Twist
from turtlesim.msg import Pose
from std_srvs.srv import Empty

from turtle_motion_py.robot_pose import (
    RobotPose, get_distance, normalize_angle, go_to_goal_speeds, inside_margins)


class RoboCleaner(Node):

    MAX_LINEAR_SPEED = 0.5             # move() refuses faster speeds
    MAX_ANGULAR_SPEED_DEGREE = 30.0    # rotate() refuses faster turns

    def __init__(self, node_name='robot_cleaner'):
        super().__init__(node_name)
        self.velocity_publisher = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        # queue depth 1: we only want the NEWEST pose, never an old one from the queue
        self.pose_subscriber = self.create_subscription(
            Pose, '/turtle1/pose', self.pose_callback, 1)
        self.pose = RobotPose()
        self.pose_received = False
        self.reset_turtlesim()
        self.wait_for_pose()

    # ------------------------------------------------------------ helpers --
    def pose_callback(self, msg):
        self.pose.set_x(msg.x)
        self.pose.set_y(msg.y)
        self.pose.set_theta(msg.theta)
        self.pose_received = True

    def reset_turtlesim(self):
        client = self.create_client(Empty, '/reset')
        while not client.wait_for_service(timeout_sec=2.0):
            self.get_logger().info('service /reset not available, waiting again...')
        future = client.call_async(Empty.Request())
        rclpy.spin_until_future_complete(self, future)
        self.get_logger().info('Turtlesim reset')

    def wait_for_pose(self):
        """Do not move before we know where we are."""
        self.pose_received = False
        while not self.pose_received:
            rclpy.spin_once(self, timeout_sec=0.1)

    def update(self):
        """Let ROS deliver the newest pose, then wait one control period."""
        rclpy.spin_once(self, timeout_sec=0.0)
        time.sleep(0.02)
        rclpy.spin_once(self, timeout_sec=0.0)

    def stop(self):
        self.velocity_publisher.publish(Twist())

    # --------------------------------------------------------------- move --
    def move(self, speed, distance, is_forward):
        """Drive straight for `distance` meters. Closed loop: uses the pose."""
        if abs(speed) > self.MAX_LINEAR_SPEED:
            self.get_logger().error(
                f'Linear speed must be lower than {self.MAX_LINEAR_SPEED}!')
            return
        velocity_message = Twist()
        velocity_message.linear.x = abs(speed) if is_forward else -abs(speed)

        start_pose = self.pose.copy()
        distance_moved = 0.0
        while distance_moved < distance:
            self.velocity_publisher.publish(velocity_message)
            self.update()
            distance_moved = get_distance(start_pose, self.pose)
        self.stop()
        self.get_logger().info(f'moved {distance_moved:.2f} m')

    # ------------------------------------------------------------- rotate --
    def rotate(self, relative_angle_degree, angular_speed_degree, clockwise):
        """Turn in place by `relative_angle_degree`. Angle first, then speed."""
        if abs(angular_speed_degree) > self.MAX_ANGULAR_SPEED_DEGREE:
            self.get_logger().error(
                f'Angular speed must be lower than {self.MAX_ANGULAR_SPEED_DEGREE} '
                'degrees per second!')
            return
        velocity_message = Twist()
        angular_speed = math.radians(abs(angular_speed_degree))
        velocity_message.angular.z = -angular_speed if clockwise else angular_speed

        previous_theta = self.pose.theta
        rotated_degree = 0.0
        while rotated_degree < relative_angle_degree:
            self.velocity_publisher.publish(velocity_message)
            self.update()
            # add the small step since the last pose, wrapped: safe across +pi / -pi
            step = normalize_angle(self.pose.theta - previous_theta)
            rotated_degree += abs(math.degrees(step))
            previous_theta = self.pose.theta
        self.stop()
        self.get_logger().info(f'rotated {rotated_degree:.1f} degrees')

    def set_desired_orientation(self, desired_absolute_angle_degree, angular_speed_degree=20.0):
        """Turn the short way until theta equals the desired absolute angle."""
        relative = normalize_angle(
            math.radians(desired_absolute_angle_degree) - self.pose.theta)
        clockwise = relative < 0
        self.rotate(math.degrees(abs(relative)), angular_speed_degree, clockwise)

    # --------------------------------------------------------- go_to_goal --
    def go_to_goal(self, goal, distance_tolerance=0.1, k_linear=1.0, k_angular=4.0):
        """Feedback control: compute the error, command a speed, repeat."""
        twist_msg = Twist()
        while True:
            linear_speed, angular_speed, distance, heading_error = \
                go_to_goal_speeds(self.pose, goal, k_linear, k_angular)
            if distance < distance_tolerance:
                break
            twist_msg.linear.x = linear_speed
            twist_msg.angular.z = angular_speed
            self.velocity_publisher.publish(twist_msg)
            self.get_logger().info(
                f'distance error = {distance:5.2f} m   '
                f'heading error = {math.degrees(heading_error):7.1f} deg',
                throttle_duration_sec=0.5)
            self.update()
        self.stop()
        self.get_logger().info(
            f'Goal reached: x={self.pose.x:.2f} y={self.pose.y:.2f} '
            f'(distance error {distance:.2f} m)')

    # ------------------------------------------------------------- spiral --
    def spiral(self, rk=0.01, wk=2.0):
        """Constant turning speed, growing forward speed: the radius v/w grows."""
        twist_msg = Twist()
        self.get_logger().info('Start spiral cleaning ...')
        while inside_margins(self.pose):        # x AND y inside 0.5 .. 10.5
            twist_msg.linear.x += rk
            twist_msg.angular.z = wk
            self.velocity_publisher.publish(twist_msg)
            self.get_logger().info(
                f'v = {twist_msg.linear.x:.2f} m/s   w = {wk:.1f} rad/s   '
                f'radius = {twist_msg.linear.x / wk:.2f} m',
                throttle_duration_sec=1.0)
            self.update()
        self.stop()
        self.get_logger().info(
            f'Spiral cleaning completed at the margin: x={self.pose.x:.2f} y={self.pose.y:.2f}')

    # --------------------------------------------------------------- grid --
    def grid(self, width=9.0, lane=1.0, speed=0.5, turn_speed=30.0):
        """Lawn-mower pattern: long lane, small step up, long lane back, ..."""
        self.go_to_goal(RobotPose(1.0, 1.0, 0.0))
        self.set_desired_orientation(0.0, turn_speed)       # face east
        turn_left = True
        while self.pose.y + lane < 10.5:
            self.move(speed, width, True)
            self.rotate(90.0, turn_speed, clockwise=not turn_left)
            self.move(speed, lane, True)
            self.rotate(90.0, turn_speed, clockwise=not turn_left)
            turn_left = not turn_left                      # zig, then zag
        self.move(speed, width, True)
        self.get_logger().info('Grid cleaning completed')


# ------------------------------------------------------------------ mains --
def run(task):
    """Start ROS, run one task, and always stop the robot at the end."""
    rclpy.init(signal_handler_options=SignalHandlerOptions.NO)
    cleaner = RoboCleaner()
    try:
        task(cleaner)
    except KeyboardInterrupt:
        cleaner.get_logger().info('Ctrl-C: stopping the robot')
    cleaner.stop()
    cleaner.destroy_node()
    rclpy.try_shutdown()


def main_move_rotate(args=None):
    def task(cleaner):
        cleaner.move(0.5, 2.0, True)
        cleaner.rotate(90.0, 30.0, False)
        cleaner.move(0.5, 2.0, True)
    run(task)


def main_go_to_goal(args=None):
    def task(cleaner):
        x = cleaner.declare_parameter('x', 9.0).value
        y = cleaner.declare_parameter('y', 9.0).value
        k_linear = cleaner.declare_parameter('k_linear', 1.0).value
        k_angular = cleaner.declare_parameter('k_angular', 4.0).value
        cleaner.get_logger().info(f'Going to the goal ({x}, {y})')
        cleaner.go_to_goal(RobotPose(x, y), k_linear=k_linear, k_angular=k_angular)
    run(task)


def main_spiral(args=None):
    run(lambda cleaner: cleaner.spiral())


def main_grid(args=None):
    def task(cleaner):
        lane = cleaner.declare_parameter('lane', 1.0).value      # meters between lanes
        cleaner.grid(lane=lane)
    run(task)
