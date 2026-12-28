"""The new parts of Bug1: a wall on each side, and the switch. No ROS here."""
from simple_bug0.behaviors import follow_wall, NEAR, WALL

RIGHT = -1
LEFT = 1


def follow_side(front, wall, side):
    """Return the speeds: keep the wall on the right or on the left side."""
    forward, turn = follow_wall(front, wall)
    return forward, -side * turn


def switch(state, distance, view, wall, lap):
    """Return the next state: GO, LAP, TURN, TO Q, DONE or NO WAY."""
    if distance < 0.15:
        return 'DONE'
    if state == 'GO' and view < NEAR:
        return 'NO WAY' if lap and lap.at_best() else 'LAP'
    if state == 'LAP' and lap.complete():
        return 'TURN'
    if state == 'TURN' and wall < 2 * WALL:
        return 'TO Q'
    if state == 'TO Q' and lap.at_best():
        return 'GO'
    return state
