# ros2_robotics_course — course_labs/c2_lab1_go_to_goal.py
# Course 2, Lab 1 (STARTER): drive turtlesim to goals with a P controller.
# Complete TODO 1-4 (labs/c2_lab1_turtle_go_to_goal.md). Check them with: ./course check c2_lab1
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 run turtlesim turtlesim_node
#   ros2 run course_labs c2_lab1_go_to_goal 8 8            # one goal
#   ros2 run course_labs c2_lab1_go_to_goal square 2 2 6   # a square: corner (2, 2), side 6
import math
import sys

import rclpy
from rclpy.node import Node
from rclpy.signals import SignalHandlerOptions
from geometry_msgs.msg import Twist
from turtlesim.msg import Pose

K_LINEAR = 1.0                    # (m/s) per metre of distance error
K_ANGULAR = 4.0                   # (rad/s) per radian of heading error
MAX_LINEAR = 2.0                  # m/s
MAX_ANGULAR = 3.0                 # rad/s
AIM_FIRST = math.radians(45)      # turn on the spot while the error is larger than this
TOLERANCE = 0.1                   # m: close enough to the goal


def clamp(value, limit):
    """Keep value between -limit and +limit."""
    return max(-limit, min(limit, value))


# ---------------------------------------------------------------- TODO 1 --
def distance(x, y, gx, gy):
    """Straight-line distance from (x, y) to the goal (gx, gy)."""
    # TODO 1: Pythagoras. One line with math.sqrt (or math.hypot).
    return math.inf               # placeholder: "very far", so the turtle never arrives


# ---------------------------------------------------------------- TODO 2 --
def angle_wrap(a):
    """The same angle, between -pi and +pi."""
    # TODO 2: one line: math.atan2(math.sin(a), math.cos(a)).
    # Example: 3*pi/2 (270 deg) must become -pi/2 (-90 deg).
    return a


# ---------------------------------------------------------------- TODO 3 --
def go_to_goal_command(x, y, theta, gx, gy):
    """Velocity command (v, w) that brings the turtle closer to the goal."""
    # TODO 3: two proportional controllers.
    #   1. d = distance to the goal                                  (TODO 1)
    #   2. heading_error = angle_wrap(atan2(gy - y, gx - x) - theta)  (TODO 2)
    #   3. w = K_ANGULAR * heading_error, limited with clamp(..., MAX_ANGULAR)
    #   4. v = K_LINEAR * d, limited with clamp(..., MAX_LINEAR)
    #   5. if abs(heading_error) > AIM_FIRST: v = 0.0  (turn first, then drive)
    v = 0.0
    w = 0.0
    return v, w


# ---------------------------------------------------------------- TODO 4 --
def square_waypoints(x0, y0, side):
    """The four corners of a square, counter-clockwise, ending where it started."""
    # TODO 4: return a list of 4 (x, y) tuples. Start by going +x (east),
    # then +y (north), then back west, then back south to (x0, y0).
    return []


# ------------------------------------------------- given: the ROS node --
class GoToGoalLab(Node):

    def __init__(self, goals):
        super().__init__('c2_lab1_go_to_goal')
        self.goals = goals
        self.pose = None
        self.cmd_publisher = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        self.create_subscription(Pose, '/turtle1/pose', self.pose_callback, 10)
        self.timer = self.create_timer(0.05, self.control_loop)     # 20 Hz
        self.get_logger().info(f'goals: {goals}')

    def pose_callback(self, msg):
        self.pose = msg

    def control_loop(self):
        if self.pose is None or not self.goals:
            return
        gx, gy = self.goals[0]
        if distance(self.pose.x, self.pose.y, gx, gy) < TOLERANCE:
            self.get_logger().info(
                f'GOAL ({gx}, {gy}) reached at ({self.pose.x:.2f}, {self.pose.y:.2f})')
            self.goals.pop(0)
            self.stop()
            if not self.goals:
                self.get_logger().info('ALL GOALS reached')
            return
        v, w = go_to_goal_command(self.pose.x, self.pose.y, self.pose.theta, gx, gy)
        cmd = Twist()
        cmd.linear.x = float(v)
        cmd.angular.z = float(w)
        self.cmd_publisher.publish(cmd)

    def stop(self):
        self.cmd_publisher.publish(Twist())


def parse_goals(argv):
    """'8 8' -> [(8, 8)];  'square 2 2 6' -> the square;  nothing -> [(8, 8)]."""
    if argv and argv[0] == 'square':
        x0, y0, side = (float(a) for a in argv[1:4])
        return square_waypoints(x0, y0, side)
    if len(argv) >= 2:
        return [(float(argv[0]), float(argv[1]))]
    return [(8.0, 8.0)]


def main(args=None):
    rclpy.init(args=args, signal_handler_options=SignalHandlerOptions.NO)
    argv = rclpy.utilities.remove_ros_args(sys.argv)[1:]
    node = GoToGoalLab(parse_goals(argv))
    try:
        while rclpy.ok() and node.goals:
            rclpy.spin_once(node, timeout_sec=0.1)
    except KeyboardInterrupt:
        pass
    node.stop()
    node.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()
