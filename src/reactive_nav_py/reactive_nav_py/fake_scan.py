# ros2_robotics_course — reactive_nav_py/fake_scan.py
# Publish a synthetic /scan with TurtleBot3 LDS-01 geometry (test tool).
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.

"""
Publish a synthetic /scan with TurtleBot3 LDS-01 geometry (test tool).

Course 2, lab m7. Lets you check the avoider's sensing rules without Gazebo:

    ros2 run reactive_nav_py fake_scan --ros-args -p pattern:=covered
    ros2 run reactive_nav_py fake_scan --ros-args -p pattern:=wall -p stop_after:=3.0

pattern (every beam the same):
    covered     nan: a covered or broken laser (the sensor does not know)
    below_min   0.01 m, below range_min (invalid too)
    no_return   +inf: nothing within range_max (REP 117)
    wall        0.30 m: a real obstacle
    open        2.0 m
(The names are words on purpose: ROS reads -p pattern:=nan as a number.)
stop_after: seconds after which publishing stops (0 = never), to see the
watchdog stop the robot.
"""

import math

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import LaserScan

N_BEAMS = 360
RANGE_MIN, RANGE_MAX = 0.12, 3.5

PATTERNS = {
    'covered': float('nan'),
    'below_min': 0.01,
    'no_return': math.inf,
    'wall': 0.30,
    'open': 2.0,
}


def make_ranges(pattern, n=N_BEAMS):
    """Build the ranges list for one named pattern."""
    return [PATTERNS[pattern]] * n


class FakeScan(Node):

    def __init__(self):
        super().__init__('fake_scan')
        self.pattern = self.declare_parameter('pattern', 'open').value
        self.stop_after = self.declare_parameter('stop_after', 0.0).value
        if self.pattern not in PATTERNS:
            raise ValueError(f'pattern must be one of {sorted(PATTERNS)}')
        self.pub = self.create_publisher(LaserScan, 'scan', qos_profile_sensor_data)
        self.t0 = self.get_clock().now()
        self.create_timer(0.2, self.tick)           # 5 Hz, like the LDS-01
        self.get_logger().info(f'publishing /scan: pattern {self.pattern}')

    def tick(self):
        elapsed = (self.get_clock().now() - self.t0).nanoseconds * 1e-9
        if self.stop_after > 0.0 and elapsed > self.stop_after:
            return
        s = LaserScan()
        s.header.frame_id = 'base_scan'
        s.header.stamp = self.get_clock().now().to_msg()
        s.angle_min = 0.0
        s.angle_increment = 2.0 * math.pi / N_BEAMS
        s.angle_max = s.angle_increment * (N_BEAMS - 1)
        s.range_min, s.range_max = RANGE_MIN, RANGE_MAX
        s.ranges = make_ranges(self.pattern)
        self.pub.publish(s)


def main(args=None):
    rclpy.init(args=args)
    node = FakeScan()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
