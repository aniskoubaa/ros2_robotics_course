#!/usr/bin/env python3
# ros2_robotics_course — course_labs/c2_lab2_avoider.py
# Lab c2_lab2: a TurtleBot3 that wanders in the arena without hitting anything.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.

"""
Lab c2_lab2: a TurtleBot3 that wanders in the arena without hitting anything.

    terminal 1:   ./course sim avoid           (or: ros2 launch course_worlds avoid_world.launch.py)
    terminal 2:   ros2 run course_labs c2_lab2_avoider
    terminal 3:   ./course monitor c2_lab2     (measures your run for the report)

Test your TODOs without the simulator:   ./course check c2_lab2

This is REACTIVE navigation (course 2, lesson
"Obstacle Avoidance on TurtleBot3"): no map, no goal, no
memory. Every scan, the robot does the same three steps:

    SENSE   one SectorReport for front, left and right     <-- TODO 1 and TODO 2
    DECIDE  choose (v, omega)                              <-- TODO 3
    ACT     publish it on /cmd_vel                         (written for you)

Your avoider improves on the lesson's in one way: in FORWARD it slows down
when something is ahead, and it steers a little toward the more open side.

Rules you must keep (lesson "Obstacle Avoidance on TurtleBot3"):
  * a sector with too few valid or no-return beams is UNKNOWN, never clear:
    the robot stops (a covered laser must not look like open space)
  * two thresholds (STOP_DIST < CLEAR_DIST): hysteresis, no stop-go-stop
  * the turn direction is chosen ONCE, when the turn starts
The node already stops the robot when /scan is older than 0.5 s and when
you press Ctrl+C.
"""

import math
import signal

import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from rclpy.signals import SignalHandlerOptions
from reactive_nav_py.cmd_vel import CmdVel
from reactive_nav_py.watchdog import SCAN_TIMEOUT, Watchdog
from sensor_msgs.msg import LaserScan

# ---- the numbers you may tune (Task 4) ----------------------------------
STOP_DIST = 0.50      # m: front closer than this -> start turning
CLEAR_DIST = 0.70     # m: front farther than this -> drive again
SLOW_DIST = 1.20      # m: from here down to STOP_DIST, drive slower
FORWARD_SPEED = 0.18  # m/s (the Burger's maximum is 0.22)
MIN_SPEED = 0.06      # m/s: the slowest forward speed
TURN_SPEED = 0.8      # rad/s
SIDE_GAIN = 0.4       # rad/s per meter of (left - right): steer to open space
MIN_KNOWN_FRACTION = 0.5

FRONT = (-20.0, 20.0)  # degrees, 0 = ahead, + = left
LEFT = (20.0, 60.0)
RIGHT = (-60.0, -20.0)

VALID, NO_RETURN, INVALID = 'VALID', 'NO_RETURN', 'INVALID'
CLEAR, BLOCKED, UNKNOWN = 'CLEAR', 'BLOCKED', 'UNKNOWN'
FORWARD, TURN = 'FORWARD', 'TURN'


def classify_range(r, range_min, range_max):
    """Return VALID, NO_RETURN or INVALID for one range reading.

    TODO 1a (lesson "Obstacle Avoidance on TurtleBot3", scan_sectors.py):
      nan                         -> INVALID   (the sensor does not know)
      +inf                        -> NO_RETURN (nothing within range_max)
      range_min <= r <= range_max -> VALID
      anything else               -> INVALID   (-inf, too close, too far)
    Check nan FIRST: every comparison with nan is False.
    """
    # --- TODO 1a: write your code here
    raise NotImplementedError('TODO 1a')


def beam_angle_deg(scan, i):
    """Return the angle of beam i in degrees, folded into -180 .. 180.

    TODO 1b: angle = scan.angle_min + i * scan.angle_increment (radians).
    Convert to degrees, then fold: (a + 180) % 360 - 180, so that a beam
    pointing right reads -90, not 270.
    """
    # --- TODO 1b: write your code here
    raise NotImplementedError('TODO 1b')


class SectorReport:
    """What one sector of one scan says: the nearest valid range and the beam counts."""

    def __init__(self, nearest=math.inf, n_valid=0, n_no_return=0, n_invalid=0):
        self.nearest = nearest
        self.n_valid = n_valid
        self.n_no_return = n_no_return
        self.n_invalid = n_invalid

    def status(self, threshold):
        """Return CLEAR, BLOCKED or UNKNOWN for a safety distance (m).

        TODO 2b: the sector is UNKNOWN when it has no beams, or when
        n_valid + n_no_return < MIN_KNOWN_FRACTION * (all its beams).
        Otherwise CLEAR if nearest > threshold, else BLOCKED.
        (All no-return beams: nearest stays inf, so the sector is CLEAR.)
        """
        # --- TODO 2b: write your code here
        raise NotImplementedError('TODO 2b')


def sector_report(scan, from_deg, to_deg):
    """Count the beams between two angles (degrees) and find the nearest valid one.

    TODO 2a: for every beam i whose beam_angle_deg(scan, i) is in
    [from_deg, to_deg]: classify it with classify_range(), count it in
    n_valid, n_no_return or n_invalid, and keep the smallest VALID range in
    nearest. Return a SectorReport.
    """
    # --- TODO 2a: write your code here
    raise NotImplementedError('TODO 2a')


def clamp(value, low, high):
    """Limit value to low .. high."""
    return max(low, min(high, value))


class Avoider:
    """The two-state decision. decide() is called once per scan."""

    def __init__(self):
        self.state = FORWARD
        self.turn_dir = 1.0          # +1 left, -1 right; chosen once per turn

    def decide(self, front, left, right):
        """Return (v, omega) from three SectorReports.

        TODO 3 (lesson "Obstacle Avoidance on TurtleBot3", avoid_logic.py, plus two improvements):
          3a. front.status(STOP_DIST) is UNKNOWN -> return (0.0, 0.0), keep the state.
          3b. FORWARD and front.nearest < STOP_DIST -> state TURN, and choose
              turn_dir ONCE: +1.0 if open(left) >= open(right), else -1.0,
              where open(s) = s.nearest if s is not UNKNOWN, else -1.0.
              TURN and front.nearest > CLEAR_DIST -> state FORWARD.
          3c. TURN: return (0.0, turn_dir * TURN_SPEED).
          3d. FORWARD: slow down near obstacles and steer to open space:
                v = FORWARD_SPEED * (front.nearest - STOP_DIST) / (SLOW_DIST - STOP_DIST),
                    limited to MIN_SPEED .. FORWARD_SPEED   (front inf -> FORWARD_SPEED)
                omega = SIDE_GAIN * (L - R), limited to -TURN_SPEED .. TURN_SPEED,
                    where L, R = left/right nearest with inf replaced by 3.5 m
                    (an UNKNOWN side counts as 0.0 m: do not steer into it)
        """
        # --- TODO 3: write your code here
        raise NotImplementedError('TODO 3')

    @staticmethod
    def open(side):
        """Return how open a side is: its nearest range, or -1.0 when UNKNOWN."""
        return -1.0 if side.status(STOP_DIST) == UNKNOWN else side.nearest


# ------------------------------------------------------------------------
# Below: the ROS node. Already written; read it, you do not need to change it.
# ------------------------------------------------------------------------
class LabAvoider(Node):

    def __init__(self):
        super().__init__('c2_lab2_avoider')
        self.cmd = CmdVel(self, 'cmd_vel')             # TwistStamped on the TurtleBot3
        self.avoider = Avoider()
        self.watchdog = Watchdog(SCAN_TIMEOUT)
        self.create_subscription(LaserScan, 'scan', self.on_scan, qos_profile_sensor_data)
        self.create_timer(0.1, self.check_scan)
        self.count = 0

    def on_scan(self, scan):
        self.watchdog.fed()
        front = sector_report(scan, *FRONT)            # SENSE
        left = sector_report(scan, *LEFT)
        right = sector_report(scan, *RIGHT)
        v, omega = self.avoider.decide(front, left, right)   # DECIDE
        self.cmd.send(v, omega)                        # ACT
        self.count += 1
        if self.count % 5 == 0:                        # once per second (5 Hz scans)
            self.get_logger().info(
                f'front {front.nearest:5.2f}  left {left.nearest:5.2f}  '
                f'right {right.nearest:5.2f}  {self.avoider.state:<7} '
                f'v={v:.2f} omega={omega:+.2f}')

    def check_scan(self):
        if self.watchdog.stale():
            self.cmd.send(0.0, 0.0)


def main(args=None):
    rclpy.init(args=args, signal_handler_options=SignalHandlerOptions.NO)
    signal.signal(signal.SIGTERM, signal.default_int_handler)
    node = LabAvoider()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.cmd.stop(times=5)
        node.get_logger().info('stopped: zero velocity sent 5 times')
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
