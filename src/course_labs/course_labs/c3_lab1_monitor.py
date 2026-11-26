# ros2_robotics_course — course_labs/c3_lab1_monitor.py
# Course 3, Lab 1: measure a live run of the obstacle locator and the sonar frame.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   cd ~/ros2_ws/src/ros2_robotics_course/labs/c3_lab1
#   ros2 launch riotu_description sim.launch.py model:=$PWD/riotu_with_sonar.urdf.xacro
#   ros2 run course_labs c3_lab1_obstacle_locator
#   ros2 run course_labs c3_lab1_monitor            # 20 s;  c3_lab1_monitor 40  for 40 s
#
# The monitor finds the closest obstacle ITSELF (with TF2's do_transform_point)
# and compares it with what your node publishes on /closest_obstacle. It also
# reads the transform base_link -> sonar_link (part C). The summary is printed
# and saved in $COURSE_LAB_DIR (default: the current folder) as c3_lab1_run_<time>.txt.
import math
import os
import sys
import time

from geometry_msgs.msg import PointStamped
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from rclpy.time import Time
from sensor_msgs.msg import LaserScan
from tf2_geometry_msgs import do_transform_point
from tf2_ros import TransformException
from tf2_ros.buffer import Buffer
from tf2_ros.transform_listener import TransformListener

MAX_ERROR = 0.02          # m: your point and the monitor's point must agree
MIN_MESSAGES = 20
SONAR_XYZ = (-0.2, 0.0, 0.05)
SONAR_YAW = math.pi


class LabMonitor(Node):

    def __init__(self, duration):
        super().__init__('c3_lab1_monitor')
        self.duration = duration
        self.buffer = Buffer()
        self.listener = TransformListener(self.buffer, self)
        self.expected = {}          # scan stamp -> (x, y) found by the monitor
        self.errors = []            # distance between your point and the monitor's
        self.frames = set()
        self.messages = 0
        self.create_subscription(LaserScan, '/riotu/scan', self.scan_callback,
                                 qos_profile_sensor_data)
        self.create_subscription(PointStamped, '/closest_obstacle', self.point_callback, 10)
        self.start = time.monotonic()
        self.get_logger().info(f'monitor ready for {duration:.0f} s: start your node now')

    def scan_callback(self, scan):
        best = None
        for i, r in enumerate(scan.ranges):
            if math.isfinite(r) and scan.range_min <= r <= scan.range_max:
                if best is None or r < best[0]:
                    best = (r, scan.angle_min + i * scan.angle_increment)
        if best is None:
            return
        try:
            tf = self.buffer.lookup_transform('odom', scan.header.frame_id, Time())
        except TransformException:
            return
        p = PointStamped()
        p.header.frame_id = scan.header.frame_id
        p.point.x = best[0] * math.cos(best[1])
        p.point.y = best[0] * math.sin(best[1])
        q = do_transform_point(p, tf)
        stamp = (scan.header.stamp.sec, scan.header.stamp.nanosec)
        self.expected[stamp] = (q.point.x, q.point.y)

    def point_callback(self, msg):
        self.messages += 1
        self.frames.add(msg.header.frame_id)
        stamp = (msg.header.stamp.sec, msg.header.stamp.nanosec)
        if stamp in self.expected:
            ex, ey = self.expected[stamp]
            self.errors.append(math.hypot(msg.point.x - ex, msg.point.y - ey))

    def sonar_report(self):
        try:
            tf = self.buffer.lookup_transform('base_link', 'sonar_link', Time())
        except TransformException:
            return False, 'sonar_link: not found (load labs/c3_lab1/riotu_with_sonar.urdf.xacro)'
        t = tf.transform.translation
        q = tf.transform.rotation
        yaw = math.atan2(2.0 * (q.w * q.z + q.x * q.y), 1.0 - 2.0 * (q.y * q.y + q.z * q.z))
        xyz_ok = all(abs(a - b) < 1e-3 for a, b in zip((t.x, t.y, t.z), SONAR_XYZ))
        yaw_ok = abs(math.remainder(yaw - SONAR_YAW, 2.0 * math.pi)) < 0.01
        text = (f'sonar_link: xyz ({t.x:.3f}, {t.y:.3f}, {t.z:.3f}) '
                f'yaw {math.degrees(yaw):.1f} deg')
        return xyz_ok and yaw_ok, text

    def finished(self):
        return time.monotonic() - self.start > self.duration

    def summary(self):
        lines = ['Course 3, Lab 1: monitor summary',
                 f'messages on /closest_obstacle: {self.messages}',
                 f'frame_id: {", ".join(sorted(self.frames)) or "-"}',
                 f'points compared: {len(self.errors)}']
        ok = self.messages >= MIN_MESSAGES and self.frames == {'odom'} and self.errors
        if self.errors:
            mean = sum(self.errors) / len(self.errors)
            lines.append(f'error vs monitor: mean {mean:.4f} m, max {max(self.errors):.4f} m')
            ok = ok and mean < MAX_ERROR
        sonar_ok, sonar_text = self.sonar_report()
        lines.append(sonar_text)
        lines.append(f'part A+B (locator): {"PASS" if ok else "NOT YET"}')
        lines.append(f'part C (sonar frame): {"PASS" if sonar_ok else "NOT YET"}')
        return '\n'.join(lines)


def main(args=None):
    duration = float(sys.argv[1]) if len(sys.argv) > 1 and not sys.argv[1].startswith('-') \
        else 20.0
    rclpy.init(args=args)
    node = LabMonitor(duration)
    try:
        while rclpy.ok() and not node.finished():
            rclpy.spin_once(node, timeout_sec=0.1)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    text = node.summary()
    print(text)
    folder = os.environ.get('COURSE_LAB_DIR', os.getcwd())
    path = os.path.join(folder, time.strftime('c3_lab1_run_%Y%m%d_%H%M%S.txt'))
    with open(path, 'w') as f:
        f.write(text + '\n')
    print(f'saved: {path}')
    node.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()
