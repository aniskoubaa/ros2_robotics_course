# ros2_robotics_course — robot_sensors_py/scan_info.py
# Module "Laser Scanners":
# Read /scan and print the closest obstacle in front, left, right and back.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 launch turtlebot3_gazebo turtlebot3_world.launch.py
#   ros2 run robot_sensors_py scan_info
#   (also works on a recorded bag:  ros2 bag play my_scan_bag)
import math

import rclpy
from rclpy.node import Node
from rclpy.signals import SignalHandlerOptions
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import LaserScan

from robot_sensors_py.sensor_math import is_valid_range, sector_text

# sector name -> (from, to) in degrees; 0 = straight ahead, positive = to the left
SECTORS = {
    'front': (-15.0, 15.0),
    'left': (75.0, 105.0),
    'right': (-105.0, -75.0),
    'back': (165.0, -165.0),
}


class ScanInfo(Node):

    def __init__(self):
        super().__init__('scan_info')
        # sensor data QoS: best effort, like the laser driver publishes it
        self.scan_subscriber = self.create_subscription(
            LaserScan, '/scan', self.scan_callback, qos_profile_sensor_data)
        self.first = True

    def scan_callback(self, msg):
        if self.first:
            self.first = False
            self.get_logger().info(
                f'{len(msg.ranges)} beams from {math.degrees(msg.angle_min):.0f} '
                f'to {math.degrees(msg.angle_max):.0f} deg, one every '
                f'{math.degrees(msg.angle_increment):.1f} deg; '
                f'valid range {msg.range_min:.2f} .. {msg.range_max:.2f} m')

        valid = sum(1 for r in msg.ranges
                    if is_valid_range(r, msg.range_min, msg.range_max))
        text = []
        for name, (low, high) in SECTORS.items():
            text.append(name + '=' + sector_text(
                msg.ranges, msg.angle_min, msg.angle_increment,
                msg.range_min, msg.range_max, low, high))
        self.get_logger().info(
            f'valid beams {valid}/{len(msg.ranges)}   ' + '   '.join(text),
            throttle_duration_sec=1.0)


def main(args=None):
    # We handle Ctrl-C ourselves (KeyboardInterrupt), so the node always ends cleanly.
    rclpy.init(args=args, signal_handler_options=SignalHandlerOptions.NO)
    node = ScanInfo()
    try:
        # spin in small steps, so Ctrl-C is seen even when no message arrives
        while rclpy.ok():
            rclpy.spin_once(node, timeout_sec=0.1)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()
