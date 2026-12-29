# ros2_robotics_course — turtle_motion_py/robot_pose.py
# Lesson "Robot Pose and Distance":
# The robot pose (x, y, theta) and the small math every controller needs.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
# No ROS in this file, so it can be tested with plain pytest.
import math


class RobotPose:
    """Where the robot is (x, y in meters) and where it faces (theta in radians)."""

    def __init__(self, x=0.0, y=0.0, theta=0.0):
        self.x = x
        self.y = y
        self.theta = theta

    def get_x(self):
        return self.x

    def set_x(self, x):
        self.x = x

    def get_y(self):
        return self.y

    def set_y(self, y):
        self.y = y

    def get_theta(self):
        return self.theta

    def set_theta(self, theta):
        self.theta = theta

    def copy(self):
        return RobotPose(self.x, self.y, self.theta)

    def __str__(self):
        return f'RobotPose(x={self.x:.2f}, y={self.y:.2f}, theta={self.theta:.2f})'


def get_distance(start, destination):
    """Straight-line (Euclidean) distance between two poses."""
    return math.sqrt((destination.x - start.x) ** 2 + (destination.y - start.y) ** 2)


def normalize_angle(angle):
    """Wrap an angle into [-pi, pi].

    Example: the heading error from 170 degrees to -170 degrees is +20 degrees,
    not -340 degrees. Without this, the robot turns the long way round.
    """
    return math.atan2(math.sin(angle), math.cos(angle))


def go_to_goal_speeds(pose, goal, k_linear=1.0, k_angular=4.0):
    """Two proportional (P) controllers: lesson "Go to Goal".

    linear speed  = k_linear  * distance to the goal
    angular speed = k_angular * heading error (wrapped)
    Returns (linear_speed, angular_speed, distance, heading_error).
    """
    distance = get_distance(pose, goal)
    desired_angle_goal = math.atan2(goal.y - pose.y, goal.x - pose.x)
    heading_error = normalize_angle(desired_angle_goal - pose.theta)
    linear_speed = k_linear * distance
    angular_speed = k_angular * heading_error
    return linear_speed, angular_speed, distance, heading_error


def inside_margins(pose, low=0.5, high=10.5):
    """True while x AND y are both inside the turtlesim window margins."""
    return (low <= pose.x <= high) and (low <= pose.y <= high)
