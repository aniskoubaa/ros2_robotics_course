#!/usr/bin/env python3
# ros2_robotics_course — course_labs/c2_lab3_bug2.py
# Lab c2_lab3: Bug2 on TurtleBot3, around the cup to the goal.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.

"""
Lab c2_lab3: Bug2 on TurtleBot3, around the cup to the goal.

    terminal 1:   ./course sim bug             (or: ros2 launch course_worlds bug_world.launch.py)
    terminal 2:   ./course monitor c2_lab3     (start it FIRST: it measures your run)
    terminal 3:   ros2 run course_labs c2_lab3_bug2 --ros-args -p goal_x:=5.0 -p goal_y:=0.0

Test your TODOs without the simulator:   ./course check c2_lab3

Bug2 (course 2, module "Bug Algorithms") has two behaviors and one leave rule:

    GO_TO_GOAL   turn toward G, drive when roughly aimed        (written for you)
    FOLLOW_WALL  keep the obstacle on the RIGHT at WALL_DIST    <-- TODO 2
    leave        on the m-line, closer to G than H was          <-- TODO 1 and TODO 3
    give up      back at H with no leave point: UNREACHABLE     <-- TODO 4

The m-line is the straight segment from the start S to the goal G.
H is the hit point: where the robot first met the obstacle.
"""

import math
import signal

import rclpy
from nav_msgs.msg import Odometry
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from rclpy.signals import SignalHandlerOptions
from reactive_nav_py.cmd_vel import CmdVel
from reactive_nav_py.scan_sectors import scan_sector, UNKNOWN
from reactive_nav_py.watchdog import SCAN_TIMEOUT, Watchdog
from sensor_msgs.msg import LaserScan

GOAL_TOL = 0.15      # m: close enough to the goal
HIT_DIST = 0.45      # m: front closer than this is a hit
WALL_DIST = 0.35     # m: keep the wall this far, on the right
WALL_AHEAD = 0.60    # m: while following, turn left when the front is closer
WALL_LOST = 0.80     # m: right farther than this: the wall is lost
KP_WALL = 1.5        # rad/s per meter of wall-distance error
MLINE_TOL = 0.08     # m: this close to the m-line is "on it"
LEAVE_MARGIN = 0.10  # m: a leave point must be this much closer than H
LOOP_ARM = 0.50      # m: go this far from H before a leave or "back at H" counts
POINT_TOL = 0.20     # m: this close to H is "back at H"
V_MAX, W_MAX = 0.15, 1.0

FRONT = (-20.0, 20.0)       # degrees, 0 = ahead, + = left
RIGHT = (-110.0, -45.0)

GO_TO_GOAL, FOLLOW_WALL = 'GO_TO_GOAL', 'FOLLOW_WALL'
DONE, UNREACHABLE = 'DONE', 'UNREACHABLE'


def clamp(value, limit):
    """Limit value to -limit .. +limit."""
    return max(-limit, min(limit, value))


def wrap(angle):
    """Return any angle folded into -pi .. +pi."""
    return math.atan2(math.sin(angle), math.cos(angle))


def dist_to_mline(start, goal, p):
    """Return the distance from point p to the m-line, the SEGMENT from start to goal.

    TODO 1 (lesson "The Bug2 Node: States"): project p on the line through S and G:
        dx, dy = gx - sx, gy - sy
        t = ((px - sx) * dx + (py - sy) * dy) / (dx * dx + dy * dy)
    keep the projection on the segment: t limited to 0 .. 1,
    then return the distance from p to (sx + t * dx, sy + t * dy).
    """
    # --- TODO 1: write your code here
    raise NotImplementedError('TODO 1')


def follow_wall(front_nearest, right_nearest):
    """Return (v, omega) that keeps the obstacle on the RIGHT at WALL_DIST.

    TODO 2 (lesson "The Bug2 Node: States"), in this order:
      front_nearest < WALL_AHEAD  -> (0.0, 0.6)    wall ahead: turn left on the spot
      right_nearest > WALL_LOST   -> (0.10, -0.2)  wall lost: arc to the right
      otherwise                   -> (0.12, omega) with the P-controller
                                     omega = KP_WALL * (WALL_DIST - right_nearest),
                                     limited with clamp(omega, W_MAX)
    Too close to the wall (right < WALL_DIST): omega > 0, the robot turns left, away.
    """
    # --- TODO 2: write your code here
    raise NotImplementedError('TODO 2')


def should_leave(armed, line_dist, d, hit_dist):
    """Return True at a Bug2 leave point.

    TODO 3 (lesson "Bug2: Follow the Line to the Goal"): leave the wall only when ALL three hold:
      armed                         the robot has gone LOOP_ARM away from H
      line_dist < MLINE_TOL         it is on the m-line
      d < hit_dist - LEAVE_MARGIN   it is closer to G than H was
    (Without the last test, the robot leaves at H itself, or on the far side
    of the obstacle where the m-line is farther from G: a loop.)
    """
    # --- TODO 3: write your code here
    raise NotImplementedError('TODO 3')


def is_back_at_hit(armed, from_hit):
    """Return True when Bug2 must give up: G cannot be reached.

    TODO 4 (lesson "Run Bug2 on TurtleBot3"): the robot went round the obstacle (armed) and is back
    within POINT_TOL of H without having found a leave point.
    """
    # --- TODO 4: write your code here
    raise NotImplementedError('TODO 4')


def go_to_goal(pose, goal, d):
    """P-controller of lesson "Go to Goal": turn toward G, drive when roughly aimed."""
    x, y, yaw = pose
    angle_error = wrap(math.atan2(goal[1] - y, goal[0] - x) - yaw)
    omega = clamp(2.0 * angle_error, W_MAX)
    v = min(V_MAX, 1.0 * d) if abs(angle_error) < 0.5 else 0.0
    return v, omega


class Bug2:
    """The Bug2 state machine, built from your four functions. step() once per scan."""

    def __init__(self, goal):
        self.goal = goal
        self.start = None
        self.state = GO_TO_GOAL
        self.hit, self.hit_dist, self.armed = None, 0.0, False

    def step(self, pose, front, right):
        """Return (v, omega, event); event is a word for the log, or None."""
        if self.state in (DONE, UNREACHABLE):
            return 0.0, 0.0, None
        if self.start is None:
            self.start = pose[:2]
        d = math.dist(pose[:2], self.goal)
        if d < GOAL_TOL:
            self.state = DONE
            return 0.0, 0.0, f'DONE: {d:.2f} m from G'
        if front.status(HIT_DIST) == UNKNOWN:
            return 0.0, 0.0, 'UNKNOWN front: stop'
        if self.state == GO_TO_GOAL:
            v, omega = go_to_goal(pose, self.goal, d)
            if v == 0.0 or front.nearest >= HIT_DIST:
                return v, omega, None
            self.state = FOLLOW_WALL
            self.hit, self.hit_dist, self.armed = pose[:2], d, False
            return 0.0, 0.6, f'HIT at ({pose[0]:.2f}, {pose[1]:.2f}), {d:.2f} m from G'
        from_hit = math.dist(pose[:2], self.hit)
        self.armed = self.armed or from_hit > LOOP_ARM
        line_dist = dist_to_mline(self.start, self.goal, pose[:2])
        if should_leave(self.armed, line_dist, d, self.hit_dist):
            self.state = GO_TO_GOAL
            return 0.0, 0.0, f'LEAVE at ({pose[0]:.2f}, {pose[1]:.2f}), {d:.2f} m from G'
        if is_back_at_hit(self.armed, from_hit):
            self.state = UNREACHABLE
            return 0.0, 0.0, 'back at H, no leave point: stop'
        if right.status(WALL_DIST) == UNKNOWN:
            return 0.0, 0.0, 'UNKNOWN right: stop'
        v, omega = follow_wall(front.nearest, right.nearest)
        return v, omega, None


# ------------------------------------------------------------------------
# Below: the ROS node. Already written; read it, you do not need to change it.
# ------------------------------------------------------------------------
class LabBug2(Node):

    def __init__(self):
        super().__init__('c2_lab3_bug2')
        gx = self.declare_parameter('goal_x', 5.0).value
        gy = self.declare_parameter('goal_y', 0.0).value
        self.bug = Bug2((gx, gy))
        self.cmd = CmdVel(self, 'cmd_vel')
        self.pose = None
        self.scan_dog, self.odom_dog = Watchdog(SCAN_TIMEOUT), Watchdog(SCAN_TIMEOUT)
        self.create_subscription(Odometry, 'odom', self.on_odom, 10)
        self.create_subscription(LaserScan, 'scan', self.on_scan, qos_profile_sensor_data)
        self.create_timer(0.1, self.check_inputs)
        self.get_logger().info(f'Bug2 to G = ({gx:.2f}, {gy:.2f})')

    def on_odom(self, msg):
        p, q = msg.pose.pose.position, msg.pose.pose.orientation
        yaw = math.atan2(2.0 * (q.w * q.z + q.x * q.y), 1.0 - 2.0 * (q.y * q.y + q.z * q.z))
        self.pose = (p.x, p.y, yaw)
        self.odom_dog.fed()

    def on_scan(self, scan):
        self.scan_dog.fed()
        if self.pose is None or self.odom_dog.stale():
            return
        front, right = scan_sector(scan, *FRONT), scan_sector(scan, *RIGHT)
        v, omega, event = self.bug.step(self.pose, front, right)
        self.cmd.send(v, omega)
        if event:
            self.get_logger().info(f'{self.bug.state:<11} {event}')

    def check_inputs(self):
        if self.scan_dog.stale() or self.odom_dog.stale():
            self.cmd.send(0.0, 0.0)


def main(args=None):
    rclpy.init(args=args, signal_handler_options=SignalHandlerOptions.NO)
    signal.signal(signal.SIGTERM, signal.default_int_handler)
    node = LabBug2()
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
