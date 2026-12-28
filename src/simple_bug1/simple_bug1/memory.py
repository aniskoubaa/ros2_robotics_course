"""The memory of Bug1: one lap, and its best point. No ROS here."""
import math

from simple_bug1.behaviors import LEFT, RIGHT

CLOSE = 0.30


class Lap:
    """One lap around an obstacle. It starts at the hit point."""

    def __init__(self, hit, distance):
        self.hit = hit
        self.here = hit
        self.meters = 0.0
        self.best = hit
        self.best_distance = distance
        self.best_meters = 0.0

    def update(self, here, distance):
        """Add the driven meters, and remember the best point."""
        self.meters += math.dist(here, self.here)
        self.here = here
        if distance < self.best_distance:
            self.best = here
            self.best_distance = distance
            self.best_meters = self.meters

    def complete(self):
        """Return True when the robot is back at the hit point."""
        return self.meters > 1.0 and math.dist(self.here, self.hit) < CLOSE

    def at_best(self):
        """Return True when the robot is at the best point."""
        return math.dist(self.here, self.best) < CLOSE

    def shorter_side(self):
        """Return the side of the wall for the shorter way to the best point."""
        return RIGHT if self.best_meters < self.meters / 2 else LEFT
