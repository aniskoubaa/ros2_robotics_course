# ros2_robotics_course — turtle_motion_py/mover_timed.py
# Lesson "Stopping Conditions": stopping conditions. Move until a distance is covered, then stop.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 run turtle_motion_py mover_timed
#   ros2 run turtle_motion_py mover_timed --ros-args -p distance:=2.0 -p speed:=0.5
#
# The distance is estimated from time: distance = speed * time_spent.
# This is open-loop: the node never looks at where the turtle really is.
import time

import rclpy
from rclpy.node import Node
from rclpy.signals import SignalHandlerOptions
from geometry_msgs.msg import Twist
from std_srvs.srv import Empty


class TimedMover(Node):

    def __init__(self):
        super().__init__('timed_mover')
        self.speed = self.declare_parameter('speed', 0.3).value
        self.distance = self.declare_parameter('distance', 3.0).value
        self.publisher = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        self.reset_turtlesim()
        self.done = False
        self.t0 = time.time()
        self.timer = self.create_timer(0.5, self.timer_callback)

    def reset_turtlesim(self):
        """Call the /reset service: the turtle goes back to the center."""
        client = self.create_client(Empty, '/reset')
        while not client.wait_for_service(timeout_sec=2.0):
            self.get_logger().info('service /reset not available, waiting again...')
        future = client.call_async(Empty.Request())
        rclpy.spin_until_future_complete(self, future)
        self.get_logger().info('Turtlesim reset')

    def timer_callback(self):
        msg = Twist()
        msg.linear.x = self.speed
        time_spent = time.time() - self.t0
        distance_moved = msg.linear.x * time_spent
        self.get_logger().info(
            f'time spent = {time_spent:.1f} s   distance moved = {distance_moved:.2f} m')

        if distance_moved >= self.distance:
            # Stopping condition reached: publish a ZERO velocity, then stop the node.
            self.publisher.publish(Twist())
            self.get_logger().info('The robot has stopped')
            self.done = True
            return
        self.publisher.publish(msg)


def main(args=None):
    # We handle Ctrl-C ourselves (KeyboardInterrupt), so the node always ends cleanly.
    rclpy.init(args=args, signal_handler_options=SignalHandlerOptions.NO)
    node = TimedMover()
    try:
        while rclpy.ok() and not node.done:
            rclpy.spin_once(node, timeout_sec=0.1)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()
