"""The memory of Bug2: only the hit point. No ROS here."""
import math

AWAY = 0.50
CLOSE = 0.30


class Hit:
    """The point where the robot met the obstacle."""

    def __init__(self, point, distance):
        self.point = point
        self.distance = distance
        self.meters = 0.0
        self.away = False

    def update(self, here):
        """Measure how far the robot is from the hit point."""
        self.meters = math.dist(here, self.point)
        if self.meters > AWAY:
            self.away = True

    def back(self):
        """Return True when the robot was away, and is back."""
        return self.away and self.meters < CLOSE
