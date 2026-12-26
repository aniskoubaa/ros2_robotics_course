# ros2_robotics_course — course_labs/c2_project1_square.py
# Course 2, Project 1 (STARTER): drive a square of 1 m with your own robot driver.
# Complete TODO 1-5 (labs/c2_project1_drive_a_square.md). Check them with: ./course check c2_project1
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 launch diff_drive_driver_py robot.launch.py sim:=true rviz:=true
#   ros2 run course_labs c2_project1_square
import math

import rclpy
from rclpy.node import Node
from rclpy.signals import SignalHandlerOptions
from geometry_msgs.msg import TwistStamped
from nav_msgs.msg import Odometry

SIDE = 1.0                              # m: one side of the square
MAX_SPEED = 0.3                         # m/s
MAX_TURN = 1.0                          # rad/s
K_DISTANCE = 1.5                        # (m/s) per meter that is left
K_ANGLE = 2.0                           # (rad/s) per radian of error
NEAR = 0.01                             # m: the side is finished
ALIGNED = math.radians(1.0)             # rad: the turn is finished


def limit(value, maximum):
    """Keep value between -maximum and +maximum."""
    return max(-maximum, min(maximum, value))


# ---------------------------------------------------------------- TODO 1 --
def distance(x0, y0, x, y):
    """Straight-line distance from (x0, y0) to (x, y), in meters."""
    # TODO 1: Pythagoras. One line with math.hypot.
    return 0.0                          # placeholder: "we did not move"


# ---------------------------------------------------------------- TODO 2 --
def angle_error(goal, theta):
    """The turn that is left, from theta to goal, between -pi and +pi."""
    # TODO 2: compute e = goal - theta, then return the same angle between -pi and +pi:
    #         math.atan2(math.sin(e), math.cos(e))
    # Example: goal 180 deg, theta -179 deg. The answer is -1 deg, not 359 deg.
    return 0.0                          # placeholder


# ---------------------------------------------------------------- TODO 3 --
def straight_command(distance_left, error):
    """Go forward, and keep the direction. Return (v, w)."""
    # TODO 3: v = K_DISTANCE * distance_left, limited to MAX_SPEED
    #         w = K_ANGLE * error,            limited to MAX_TURN
    return 0.0, 0.0                     # placeholder: the robot does not move


# ---------------------------------------------------------------- TODO 4 --
def turn_command(error):
    """Turn in place. Return (v, w)."""
    # TODO 4: v is zero. w is the same as in TODO 3.
    return 0.0, 0.0                     # placeholder


# ---------------------------------------------------------------- TODO 5 --
def next_step(state, side, distance_left, error):
    """What do we do now? Return (state, side)."""
    # TODO 5: the states are 'straight', 'turn' and 'done'. side is 0, 1, 2 or 3.
    #   'straight' and distance_left < NEAR    ->  'turn', the same side
    #   'turn' and abs(error) < ALIGNED        ->  'straight', the next side
    #                                              (after side 3: 'done')
    #   in all other cases                     ->  no change
    return state, side                  # placeholder: never changes


# ------------------------------------------------- given: the ROS node --
class SquareDriver(Node):

    def __init__(self):
        super().__init__('c2_project1_square')
        self.state, self.side = 'straight', 0
        self.start = None               # where this side started: (x, y)
        self.first_theta = 0.0          # the direction of the first side
        self.publisher = self.create_publisher(TwistStamped, '/cmd_vel', 10)
        self.create_subscription(Odometry, '/odom', self.odom_callback, 10)
        self.get_logger().info('waiting for /odom')

    def odom_callback(self, msg):
        """Called for each /odom message, 20 times per second."""
        x, y = msg.pose.pose.position.x, msg.pose.pose.position.y
        q = msg.pose.pose.orientation
        theta = 2.0 * math.atan2(q.z, q.w)
        if self.start is None:
            self.start, self.first_theta = (x, y), theta
            self.get_logger().info('side 1: straight')

        # the direction that we want: the direction of this side, or of the next one
        quarter_turns = self.side + (1 if self.state == 'turn' else 0)
        goal = self.first_theta + quarter_turns * math.pi / 2.0
        distance_left = SIDE - distance(*self.start, x, y)
        error = angle_error(goal, theta)

        old = self.state
        self.state, self.side = next_step(self.state, self.side, distance_left, error)
        if self.state != old:           # change now, and send the command at the next message
            self.send(0.0, 0.0)
            if self.state == 'straight':
                self.start = (x, y)
            self.get_logger().info(
                'SQUARE FINISHED' if self.state == 'done' else f'side {self.side + 1}: {self.state}')
        elif self.state == 'straight':
            self.send(*straight_command(distance_left, error))
        elif self.state == 'turn':
            self.send(*turn_command(error))

    def send(self, v, w):
        cmd = TwistStamped()
        cmd.header.stamp = self.get_clock().now().to_msg()
        cmd.twist.linear.x = float(v)
        cmd.twist.angular.z = float(w)
        self.publisher.publish(cmd)


def main(args=None):
    # We handle Ctrl-C ourselves (KeyboardInterrupt), so the robot always stops.
    rclpy.init(args=args, signal_handler_options=SignalHandlerOptions.NO)
    node = SquareDriver()
    try:
        while rclpy.ok() and node.state != 'done':
            rclpy.spin_once(node, timeout_sec=0.1)
    except KeyboardInterrupt:
        pass
    node.send(0.0, 0.0)
    node.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()
