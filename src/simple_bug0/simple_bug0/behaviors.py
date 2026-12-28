"""The two behaviors of Bug0, and the switch. No ROS here."""

NEAR = 0.50
FREE = 2.00
WALL = 0.45


def go_to_goal(angle):
    """Return the speeds: turn to the goal, then drive."""
    if angle > 20:
        return 0.0, 0.5
    if angle < -20:
        return 0.0, -0.5
    return 0.18, 0.02 * angle


def follow_wall(front, right):
    """Return the speeds: keep the wall on the right side."""
    if front < NEAR:
        return 0.0, 0.5
    if right > 2 * WALL:
        return 0.12, -0.3
    return 0.12, 1.5 * (WALL - right)


def switch(state, distance, view):
    """Return the next state: GO, FOLLOW or DONE."""
    if distance < 0.15:
        return 'DONE'
    if state == 'GO' and view < NEAR:
        return 'FOLLOW'
    if state == 'FOLLOW' and view > min(FREE, distance):
        return 'GO'
    return state
