# ros2_robotics_course — nav2_goals_py/set_initial_pose.py
# Tell AMCL where the robot starts: the "2D Pose Estimate" button of RViz, in code.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 run nav2_goals_py set_initial_pose                      # x=0 y=0 yaw=0
#   ros2 run nav2_goals_py set_initial_pose --ros-args -p x:=0.0 -p y:=0.0 -p yaw:=0.0
#
# A map made by SLAM starts where the robot started, so (0, 0, 0) is the start pose.
#
# It publishes the pose on /initialpose, then waits for AMCL's answer on /amcl_pose
# and prints it: the check of lesson 5b ("repeat until the scan lies on the walls").
import math

from geometry_msgs.msg import PoseWithCovarianceStamped
from nav2_goals_py.poses import quaternion_to_yaw, yaw_to_quaternion
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile


class InitialPoseSetter(Node):

    def __init__(self):
        super().__init__('set_initial_pose')
        self.x = self.declare_parameter('x', 0.0).value
        self.y = self.declare_parameter('y', 0.0).value
        self.yaw = self.declare_parameter('yaw', 0.0).value

        self.publisher = self.create_publisher(PoseWithCovarianceStamped, '/initialpose', 10)
        # AMCL publishes /amcl_pose as "transient local": a late subscriber gets the last one.
        amcl_qos = QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL)
        self.create_subscription(PoseWithCovarianceStamped, '/amcl_pose',
                                 self.amcl_callback, amcl_qos)
        self.sent = False
        self.done = False
        self.timer = self.create_timer(0.5, self.send_when_ready)

    def send_when_ready(self):
        # Publish only when AMCL listens, otherwise the message is lost.
        if self.sent or self.publisher.get_subscription_count() == 0:
            return
        msg = PoseWithCovarianceStamped()
        msg.header.frame_id = 'map'
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.pose.pose.position.x = float(self.x)
        msg.pose.pose.position.y = float(self.y)
        msg.pose.pose.orientation = yaw_to_quaternion(float(self.yaw))
        # Uncertainty: 0.25 m^2 in x and y, about 0.07 rad^2 in yaw (the RViz values).
        msg.pose.covariance[0] = 0.25
        msg.pose.covariance[7] = 0.25
        msg.pose.covariance[35] = 0.0685
        self.publisher.publish(msg)
        self.sent = True
        self.get_logger().info(
            f'Initial pose sent: x={self.x:.2f} y={self.y:.2f} yaw={self.yaw:.2f} rad')

    def amcl_callback(self, msg):
        if not self.sent:
            return
        p = msg.pose.pose.position
        yaw = quaternion_to_yaw(msg.pose.pose.orientation)
        spread = math.sqrt(msg.pose.covariance[0] + msg.pose.covariance[7])
        self.get_logger().info(
            f'AMCL estimate: x={p.x:.2f} y={p.y:.2f} yaw={yaw:.2f} rad '
            f'(spread {spread:.2f} m)')
        self.done = True


def main(args=None):
    rclpy.init(args=args)
    node = InitialPoseSetter()
    try:
        while rclpy.ok() and not node.done:
            rclpy.spin_once(node, timeout_sec=0.5)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    node.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()
