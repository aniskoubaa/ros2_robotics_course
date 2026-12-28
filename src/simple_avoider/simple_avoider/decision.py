"""Decide what the robot does. No ROS here, only numbers."""

NEAR = 0.50
FREE = 0.70


def more_room(left, right):
    """Return the side with more room."""
    return 'LEFT' if left > right else 'RIGHT'


def decide(state, front, left, right):
    """Return the next state: DRIVE, LEFT, RIGHT or STOP."""
    if front == 0.0:
        return 'STOP'
    if state in ('LEFT', 'RIGHT') and front < FREE:
        return state
    if front < NEAR:
        return more_room(left, right)
    return 'DRIVE'
