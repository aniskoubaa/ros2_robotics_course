# ros2_robotics_course — nav2_goals_py/mapping_tour.py
# Drive the TurtleBot3 along a fixed route while SLAM builds the map.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 run nav2_goals_py mapping_tour --ros-args -p use_sim_time:=true
#
# In lesson 5b you drive with teleop_keyboard. This node does the same driving from a
# list of points, so a mapping run can be repeated exactly. It uses the go-to-goal idea
# of course 2: turn toward the next point, then drive to it while correcting the heading.
# The points are in the odom frame: (0, 0) is where the robot started, x points forward.
# 'spin' means one full turn on the spot, so the laser sees the room from that place.
import math
import signal

from geometry_msgs.msg import TwistStamped
from nav2_goals_py.poses import quaternion_to_yaw
from nav_msgs.msg import Odometry
import rclpy
from rclpy.node import Node
from rclpy.signals import SignalHandlerOptions

# The TurtleBot3 world: the pillars are 1.1 m apart. The route follows the two rows of gaps.
ROUTE = ['spin', (1.95, -0.05), 'spin', (3.8, -0.05), 'spin', (3.8, 1.05),
         (1.95, 1.05), 'spin', (0.0, 1.05), 'spin', (0.0, 0.0)]

FORWARD_SPEED = 0.2     # m/s
TURN_SPEED = 0.6        # rad/s, the largest turn rate used
SPIN_TIME = 2 * math.pi / 0.5   # one full turn at 0.5 rad/s


def angle_diff(a, b):
    """Return a - b, wrapped into [-pi, pi]."""
    return math.atan2(math.sin(a - b), math.cos(a - b))


class MappingTour(Node):

    def __init__(self):
        super().__init__('mapping_tour')
        self.publisher = self.create_publisher(TwistStamped, '/cmd_vel', 10)
        self.create_subscription(Odometry, '/odom', self.on_odom, 10)
        self.pose = None                 # (x, y, yaw) from odometry
        self.step = 0
        self.spin_start = None
        self.finished = False
        self.timer = self.create_timer(0.1, self.drive)

    def on_odom(self, msg):
        p = msg.pose.pose
        self.pose = (p.position.x, p.position.y, quaternion_to_yaw(p.orientation))

    def send(self, forward, turn):
        msg = TwistStamped()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = 'base_link'
        msg.twist.linear.x = forward
        msg.twist.angular.z = turn
        self.publisher.publish(msg)

    def next_step(self):
        self.step += 1
        self.spin_start = None
        if self.step == len(ROUTE):
            self.send(0.0, 0.0)
            self.get_logger().info('Route finished: save the map now')
            self.finished = True
        else:
            self.get_logger().info(f'Step {self.step + 1} of {len(ROUTE)}: {ROUTE[self.step]}')

    def drive(self):
        if self.pose is None or self.finished:
            return
        target = ROUTE[self.step]
        now = self.get_clock().now().nanoseconds * 1e-9

        if target == 'spin':                       # a full turn, timed
            if self.spin_start is None:
                self.spin_start = now
            if now - self.spin_start < SPIN_TIME:
                self.send(0.0, 0.5)
            else:
                self.next_step()
            return

        x, y, yaw = self.pose
        distance = math.hypot(target[0] - x, target[1] - y)
        heading_error = angle_diff(math.atan2(target[1] - y, target[0] - x), yaw)
        if distance < 0.05:                        # arrived
            self.send(0.0, 0.0)
            self.next_step()
        elif abs(heading_error) > 0.3:             # face the point first
            self.send(0.0, math.copysign(TURN_SPEED, heading_error))
        else:                                      # drive and correct the heading
            turn = max(-TURN_SPEED, min(TURN_SPEED, 1.5 * heading_error))
            self.send(min(FORWARD_SPEED, distance), turn)


def stop_on_sigterm(signum, frame):
    raise KeyboardInterrupt      # a kill (or timeout) stops the robot like Ctrl-C does


def main(args=None):
    # Keep ROS alive after Ctrl-C, so the last message (stop) can still be published.
    rclpy.init(args=args, signal_handler_options=SignalHandlerOptions.NO)
    signal.signal(signal.SIGTERM, stop_on_sigterm)
    node = MappingTour()
    node.get_logger().info(f'Step 1 of {len(ROUTE)}: {ROUTE[0]}')
    try:
        while rclpy.ok() and not node.finished:
            rclpy.spin_once(node, timeout_sec=0.1)
    except KeyboardInterrupt:
        pass
    node.send(0.0, 0.0)                      # always leave the robot stopped
    node.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()
