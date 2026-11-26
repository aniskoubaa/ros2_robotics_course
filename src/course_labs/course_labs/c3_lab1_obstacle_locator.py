# ros2_robotics_course — course_labs/c3_lab1_obstacle_locator.py
# Course 3, Lab 1: where is the closest obstacle in the odom frame?
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 launch riotu_description sim.launch.py              # terminal 1
#   ros2 run course_labs c3_lab1_obstacle_locator            # terminal 2
#
# For every scan: find the closest valid beam (in the laser frame), ask TF2 for
# the pose of the laser in odom, move the point into odom by hand, and publish
# it on /closest_obstacle. The log also prints TF2's own answer, so you can
# compare the two. You write TODO 1-5 in c3_lab1_frames.py and TODO 6 here.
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

from course_labs.c3_lab1_frames import (beam_to_point, closest_valid_beam,
                                        quaternion_to_yaw, transform_point_2d)

FIXED_FRAME = 'odom'


class ObstacleLocator(Node):

    def __init__(self):
        super().__init__('c3_lab1_obstacle_locator')
        self.buffer = Buffer()
        self.listener = TransformListener(self.buffer, self)
        self.publisher = self.create_publisher(PointStamped, '/closest_obstacle', 10)
        self.create_subscription(LaserScan, '/riotu/scan', self.scan_callback,
                                 qos_profile_sensor_data)
        self.count = 0

    def scan_callback(self, scan):
        beam = closest_valid_beam(scan.ranges, scan.angle_min, scan.angle_increment,
                                  scan.range_min, scan.range_max)
        if beam is None:
            self.get_logger().warn('no valid beam in this scan: obstacle unknown')
            return
        distance, angle = beam
        x_laser, y_laser = beam_to_point(distance, angle)

        # ---- TODO 6 ---------------------------------------------------------
        # Ask TF2 for the pose of the LASER frame measured in the ODOM frame.
        # lookup_transform(target_frame, source_frame, time): which frame is the
        # target here? The laser frame name is in scan.header.frame_id.
        # Replace the two TODO strings below. Time() means "the latest transform".
        try:
            tf = self.buffer.lookup_transform('TODO_target', 'TODO_source', Time())
        except TransformException as error:
            self.get_logger().info(f'waiting for TF: {error}')
            return

        t = tf.transform.translation
        q = tf.transform.rotation
        yaw = quaternion_to_yaw(q.x, q.y, q.z, q.w)
        x_odom, y_odom = transform_point_2d((x_laser, y_laser), (t.x, t.y), yaw)

        msg = PointStamped()
        msg.header.stamp = scan.header.stamp
        msg.header.frame_id = FIXED_FRAME
        msg.point.x = x_odom
        msg.point.y = y_odom
        self.publisher.publish(msg)

        # Once per second (the scan comes at about 30 Hz), compare with TF2.
        self.count += 1
        if self.count % 30 == 1:
            p = PointStamped()
            p.header.frame_id = scan.header.frame_id
            p.point.x, p.point.y = x_laser, y_laser
            p_tf2 = do_transform_point(p, tf)
            self.get_logger().info(
                f'closest {distance:.2f} m at {angle:+.2f} rad -> {FIXED_FRAME} '
                f'by hand ({x_odom:.2f}, {y_odom:.2f}), '
                f'TF2 ({p_tf2.point.x:.2f}, {p_tf2.point.y:.2f})')


def main(args=None):
    rclpy.init(args=args)
    node = ObstacleLocator()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
