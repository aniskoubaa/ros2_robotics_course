"""The switch of Bug2. No ROS here."""
from simple_bug0.behaviors import NEAR
from simple_bug2.line import can_leave


def switch(state, distance, view, line, hit):
    """Return the next state: GO, FOLLOW, DONE or NO WAY."""
    if distance < 0.15:
        return 'DONE'
    if state == 'GO' and view < NEAR:
        return 'FOLLOW'
    if state == 'FOLLOW' and can_leave(line, distance, hit):
        return 'GO'
    if state == 'FOLLOW' and hit.back():
        return 'NO WAY'
    return state
