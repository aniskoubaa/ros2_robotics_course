# ros2_robotics_course — reactive_nav_py/scan_sectors.py
# Turn a LaserScan into per-sector evidence a controller can trust.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.

"""
Turn a LaserScan into per-sector evidence a controller can trust.

Course 2, lesson "Obstacle Avoidance on TurtleBot3" (also used by the Bug2 node).
Pure Python: no ROS import, so every rule here is unit-tested headless.

One range is one of three kinds (REP 117 and sensor_msgs/LaserScan):

    VALID      range_min <= r <= range_max      a distance to something
    NO_RETURN  r == +inf                        nothing within range_max
    INVALID    nan, -inf, r < range_min,        the sensor does not know
               r > range_max (finite)

A sector is judged from all its beams, not only from the valid ones:

    UNKNOWN    fewer than MIN_KNOWN_FRACTION of the beams are VALID or
               NO_RETURN: there is not enough evidence to call it clear
    CLEAR      known, and the nearest valid range is beyond the threshold
               (all NO_RETURN gives nearest = inf: clear)
    BLOCKED    known, and the nearest valid range is at or below it

The v2 helper returned inf for a sector with no valid beam, so a covered or
broken laser (all nan) looked like open space and the robot drove forward.
"""

from dataclasses import dataclass
import math

VALID = 'VALID'
NO_RETURN = 'NO_RETURN'
INVALID = 'INVALID'

CLEAR = 'CLEAR'
BLOCKED = 'BLOCKED'
UNKNOWN = 'UNKNOWN'

MIN_KNOWN_FRACTION = 0.5   # at least half the beams must be valid or no-return


def classify_range(r, range_min, range_max):
    """Return VALID, NO_RETURN or INVALID for one range reading."""
    if math.isnan(r):
        return INVALID
    if r == math.inf:
        return NO_RETURN
    if range_min <= r <= range_max:
        return VALID
    return INVALID     # -inf, too close, too far


def beam_angle_deg(angle_min, angle_increment, i):
    """Angle of beam i in degrees, folded into -180..180 (0 ahead, + left)."""
    a = math.degrees(angle_min + i * angle_increment)
    return (a + 180.0) % 360.0 - 180.0


@dataclass
class SectorReport:
    """What one sector of one scan says, with the evidence behind it."""

    nearest: float     # nearest VALID range; inf if there is none
    n_valid: int
    n_no_return: int
    n_invalid: int

    @property
    def total(self):
        return self.n_valid + self.n_no_return + self.n_invalid

    @property
    def known(self):
        """Return True when enough beams are valid or no-return to judge the sector."""
        if self.total == 0:
            return False
        known = self.n_valid + self.n_no_return
        return known >= MIN_KNOWN_FRACTION * self.total

    def status(self, threshold):
        """Return CLEAR, BLOCKED or UNKNOWN for a safety distance (m)."""
        if not self.known:      # valid + no-return < half the beams
            return UNKNOWN
        return CLEAR if self.nearest > threshold else BLOCKED

    def describe(self):
        """One line for the log: nearest range and the beam counts."""
        near = 'inf' if self.nearest == math.inf else f'{self.nearest:.2f}'
        return (f'nearest {near} m, {self.n_valid} valid, '
                f'{self.n_no_return} no-return, {self.n_invalid} invalid')


def sector_report(ranges, angle_min, angle_increment, range_min,
                  range_max, from_deg, to_deg):
    """Count the beams between two angles (degrees) and find the nearest."""
    nearest = math.inf
    counts = {VALID: 0, NO_RETURN: 0, INVALID: 0}
    for i, r in enumerate(ranges):
        a = beam_angle_deg(angle_min, angle_increment, i)
        if not from_deg <= a <= to_deg:
            continue
        kind = classify_range(r, range_min, range_max)
        counts[kind] += 1
        if kind == VALID:
            nearest = min(nearest, r)
    return SectorReport(nearest, counts[VALID],
                        counts[NO_RETURN], counts[INVALID])


def scan_sector(scan, from_deg, to_deg):
    """sector_report() for a sensor_msgs/LaserScan (or any object with its fields)."""
    return sector_report(scan.ranges, scan.angle_min, scan.angle_increment,
                         scan.range_min, scan.range_max, from_deg, to_deg)
