# ros2_robotics_course — turtle_motion_py/mover.py
# Lesson "Turtlesim Motion in Python": publish a constant velocity to turtlesim, twice per second.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 run turtlesim turtlesim_node
#   ros2 run turtle_motion_py mover
import rclpy
from rclpy.node import Node
from rclpy.signals import SignalHandlerOptions
from geometry_msgs.msg import Twist


class TurtlesimMover(Node):

    LINEAR_SPEED = 0.3    # meters per second, forward
    ANGULAR_SPEED = 0.0   # radians per second, around the z axis

    def __init__(self):
        super().__init__('turtlesim_mover')
        self.publisher = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        timer_period = 0.5  # seconds
        self.timer = self.create_timer(timer_period, self.timer_callback)

    def timer_callback(self):
        msg = Twist()
        msg.linear.x = self.LINEAR_SPEED     # LINEAR COMPONENT
        msg.linear.y = 0.0
        msg.linear.z = 0.0
        msg.angular.x = 0.0                  # ANGULAR COMPONENT
        msg.angular.y = 0.0
        msg.angular.z = self.ANGULAR_SPEED
        self.publisher.publish(msg)
        self.get_logger().info(
            f'Publishing velocity: linear.x={msg.linear.x:.2f} '
            f'angular.z={msg.angular.z:.2f}')

    def stop(self):
        """Send one zero velocity, so the robot does not keep the last command."""
        self.publisher.publish(Twist())


def main(args=None):
    # We handle Ctrl-C ourselves, so we can still publish the stop command.
    rclpy.init(args=args, signal_handler_options=SignalHandlerOptions.NO)
    turtlesim_mover = TurtlesimMover()
    try:
        # spin in small steps, so Ctrl-C is seen even when no message arrives
        while rclpy.ok():
            rclpy.spin_once(turtlesim_mover, timeout_sec=0.1)
    except KeyboardInterrupt:
        pass
    turtlesim_mover.stop()
    turtlesim_mover.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()
