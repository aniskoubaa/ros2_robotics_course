"""The line of Bug2, and the rule to leave the wall. No ROS here."""
import math

ON_LINE = 0.08
CLOSER = 0.10


def from_line(start, goal, here):
    """Return the distance from a point to the line from start to goal."""
    base_x, base_y = goal[0] - start[0], goal[1] - start[1]
    x, y = here[0] - start[0], here[1] - start[1]
    area = abs(base_x * y - base_y * x)
    return area / math.hypot(base_x, base_y)


def can_leave(line, distance, hit):
    """Return True on the line again, and closer to the goal than the hit."""
    on_line = line < ON_LINE
    closer = distance < hit.distance - CLOSER
    return hit.away and on_line and closer
