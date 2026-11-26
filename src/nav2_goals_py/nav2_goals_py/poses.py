# ros2_robotics_course — nav2_goals_py/poses.py
# Small helpers: a heading in radians -> quaternion, and (x, y, yaw) -> PoseStamped.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
import math

from geometry_msgs.msg import PoseStamped, Quaternion


def yaw_to_quaternion(yaw):
    """Return the rotation of yaw radians around z as a quaternion (x, y, z, w)."""
    q = Quaternion()
    q.z = math.sin(yaw / 2.0)
    q.w = math.cos(yaw / 2.0)
    return q


def quaternion_to_yaw(q):
    """Return the heading (rotation around z) of a quaternion, in radians."""
    return math.atan2(2.0 * (q.w * q.z + q.x * q.y), 1.0 - 2.0 * (q.y * q.y + q.z * q.z))


def make_pose(x, y, yaw, stamp, frame='map'):
    """Return a pose in the map frame: where the robot should be, which way it faces."""
    pose = PoseStamped()
    pose.header.frame_id = frame
    pose.header.stamp = stamp
    pose.pose.position.x = float(x)
    pose.pose.position.y = float(y)
    pose.pose.orientation = yaw_to_quaternion(float(yaw))
    return pose
