"""Measure the goal and the obstacles. No ROS here."""
import math


def to_goal(pose, goal):
    """Return the distance to the goal, and its angle in degrees."""
    x, y, heading = pose
    dx = goal[0] - x
    dy = goal[1] - y
    angle = math.degrees(math.atan2(dy, dx) - heading)
    return math.hypot(dx, dy), (angle + 180) % 360 - 180


def nearest(scan, direction, width):
    """Return the nearest distance around one direction, in degrees."""
    distances = []
    for i, distance in enumerate(scan.ranges):
        angle = math.degrees(scan.angle_min + i * scan.angle_increment)
        difference = (angle - direction + 180) % 360 - 180
        if abs(difference) <= width and distance >= scan.range_min:
            distances.append(distance)
    return min(distances, default=0.0)
