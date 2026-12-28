"""Read the laser scan."""
import math


def nearest(scan, first, last):
    """Return the nearest distance between two angles, in degrees."""
    distances = []
    for i, distance in enumerate(scan.ranges):
        angle = math.degrees(scan.angle_min + i * scan.angle_increment)
        angle = (angle + 180) % 360 - 180
        if first <= angle <= last and distance >= scan.range_min:
            distances.append(distance)
    return min(distances, default=0.0)
