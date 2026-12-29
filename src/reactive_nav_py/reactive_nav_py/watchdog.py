# ros2_robotics_course — reactive_nav_py/watchdog.py
# No scan, no motion: a staleness test with an injectable clock.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.

"""
No scan, no motion: a staleness test with an injectable clock.

Course 2: obstacle avoidance and the Bug2 node. The node calls fed() in its scan callback and
stale() from a 10 Hz timer; when stale() is True it publishes zero velocity.
The clock is a parameter so the 0.5 s rule is tested without waiting.
"""

import time

SCAN_TIMEOUT = 0.5    # s: older than this, the robot is blind


class Watchdog:
    """Remembers when data last arrived; stale() is True when it is too old."""

    def __init__(self, timeout=SCAN_TIMEOUT, clock=time.monotonic):
        self.timeout = timeout
        self.clock = clock
        self.last = None              # never fed: stale from the start

    def fed(self):
        self.last = self.clock()

    def age(self):
        """Seconds since the last message, or None if none has arrived."""
        return None if self.last is None else self.clock() - self.last

    def stale(self):
        age = self.age()
        return age is None or age > self.timeout
