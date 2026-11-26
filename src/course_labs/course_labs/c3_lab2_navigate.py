# ros2_robotics_course — course_labs/c3_lab2_navigate.py
# Course 3, Lab 2 (STARTER): check three goals on your map, then navigate to them with Nav2.
# Complete TODO 1-5 (labs/c3_lab2_map_and_navigate.md). Check them with: ./course check c3_lab2
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 run course_labs c3_lab2_navigate                 # the three goals of the lab
#   ros2 run course_labs c3_lab2_navigate 1.45 -0.05 0.0  # one goal: x y yaw
import csv
import math  # noqa: F401  (you need math.floor and math.sin in TODO 1 and TODO 3)
import os
import sys
import time

from action_msgs.msg import GoalStatus
from geometry_msgs.msg import PoseStamped, PoseWithCovarianceStamped
from lifecycle_msgs.srv import GetState
from nav2_msgs.action import NavigateToPose
from nav_msgs.msg import OccupancyGrid
import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile
from rclpy.signals import SignalHandlerOptions
from rclpy.utilities import remove_ros_args

# The goals, in the frame of YOUR map: SLAM starts the map where the robot started,
# so (0, 0) is the spawn point and x points the way the robot faced. The pillars of the
# TurtleBot3 world are 1.1 m apart; these goals are in the gaps between them.
GOALS = [(1.45, -0.05, 0.0), (2.55, 1.05, 1.57), (3.70, 0.50, 0.0)]
START = (0.0, 0.0, 0.0)
GOAL_TIMEOUT = 90.0              # s: cancel a goal that takes longer


# ---------------------------------------------------------------- TODO 1 --
def world_to_cell(x, y, origin_x, origin_y, resolution):
    """Return the (column, row) of the map cell that contains the point (x, y)."""
    # TODO 1: the cell is the distance from the map origin, counted in cells.
    #   col = floor((x - origin_x) / resolution), the same for row with y.
    #   Use math.floor and int(). Lesson 5a in reverse: origin (-5.0, -3.0), resolution 0.1,
    #   the point (2.05, 1.05) (the centre of the cell) -> cell (70, 40).
    return 0, 0


# ---------------------------------------------------------------- TODO 2 --
def is_free(data, width, height, col, row):
    """Return True if the cell is inside the map and free (0 <= value < 50)."""
    # TODO 2: 1. outside the map (col or row < 0, col >= width, row >= height) -> False
    #         2. the map is stored row after row: value = data[row * width + col]
    #         3. free means 0 <= value < 50. Unknown is -1: NOT free.
    return True                   # placeholder: every goal looks free


# ---------------------------------------------------------------- TODO 3 --
def yaw_to_quaternion(yaw):
    """Return (z, w): the quaternion of a rotation of yaw radians around z."""
    # TODO 3: z = sin(yaw / 2), w = cos(yaw / 2) (lesson 1c of this course).
    #   Facing +x (yaw 0) is (0, 1). A quarter turn left (yaw pi/2) is (0.707, 0.707).
    return 0.0, 1.0               # placeholder: always facing +x


# ---------------------------------------------------------------- TODO 4 --
def result_name(status):
    """Return the name of an action result status: SUCCEEDED, ABORTED, CANCELED, UNKNOWN."""
    # TODO 4: GoalStatus.STATUS_SUCCEEDED -> 'SUCCEEDED', STATUS_ABORTED -> 'ABORTED',
    #         STATUS_CANCELED -> 'CANCELED', anything else -> 'UNKNOWN'. A dict is enough.
    return 'UNKNOWN'


# ---------------------------------------------------------------- TODO 5 --
def summarize(runs):
    """Return goals, succeeded, failed, success_rate and mean_time_s of a list of runs."""
    # TODO 5: runs is a list of dicts with 'result' and 'time_s'. Return a dict with
    #   goals          how many runs
    #   succeeded      how many have result 'SUCCEEDED'
    #   failed         goals - succeeded
    #   success_rate   succeeded / goals, between 0 and 1 (0.0 when there is no run)
    #   mean_time_s    mean time_s of the SUCCEEDED runs only (0.0 when there is none)
    return {'goals': len(runs), 'succeeded': 0, 'failed': len(runs),
            'success_rate': 0.0, 'mean_time_s': 0.0}


# ------------------------------------------------- given: the ROS node --
class NavigateLab(Node):

    def __init__(self):
        super().__init__('c3_lab2_navigate')
        latched = QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL)
        self.create_subscription(OccupancyGrid, '/map', self.on_map, latched)
        self.create_subscription(PoseWithCovarianceStamped, '/amcl_pose', self.on_amcl, latched)
        self.initial_pose_pub = self.create_publisher(PoseWithCovarianceStamped,
                                                      '/initialpose', 10)
        self.client = ActionClient(self, NavigateToPose, 'navigate_to_pose')
        self.map = None
        self.localized = False
        self.active_goal = None          # the goal Nav2 is working on, to cancel it on Ctrl-C

    def on_map(self, msg):
        self.map = msg

    def on_amcl(self, msg):
        self.localized = True

    def wait(self, condition, seconds):
        end = time.time() + seconds
        while rclpy.ok() and not condition() and time.time() < end:
            rclpy.spin_once(self, timeout_sec=0.2)
        return condition()

    def wait_for_nav2(self):
        """Nav2 servers are lifecycle nodes: wait until bt_navigator is 'active'."""
        client = self.create_client(GetState, '/bt_navigator/get_state')
        client.wait_for_service()
        while rclpy.ok():
            future = client.call_async(GetState.Request())
            rclpy.spin_until_future_complete(self, future)
            if future.result().current_state.label == 'active':
                return
            time.sleep(1.0)

    def set_initial_pose(self, x, y, yaw):
        """Tell AMCL where the robot is: the 2D Pose Estimate of RViz."""
        msg = PoseWithCovarianceStamped()
        msg.header.frame_id = 'map'
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.pose.pose.position.x = x
        msg.pose.pose.position.y = y
        msg.pose.pose.orientation.z, msg.pose.pose.orientation.w = yaw_to_quaternion(yaw)
        msg.pose.covariance[0] = msg.pose.covariance[7] = 0.25
        msg.pose.covariance[35] = 0.0685
        self.wait(lambda: self.initial_pose_pub.get_subscription_count() > 0, 30.0)
        self.initial_pose_pub.publish(msg)
        self.get_logger().info(f'Initial pose: x={x} y={y} yaw={yaw}')
        return self.wait(lambda: self.localized, 30.0)

    def check_goal(self, x, y):
        """Check with TODO 1 and TODO 2 that the goal is on a free cell of the map."""
        info = self.map.info
        col, row = world_to_cell(x, y, info.origin.position.x, info.origin.position.y,
                                 info.resolution)
        return is_free(self.map.data, info.width, info.height, col, row), (col, row)

    def navigate(self, x, y, yaw):
        """Send one NavigateToPose goal and wait for its result. Return (result, seconds)."""
        goal = NavigateToPose.Goal()
        goal.pose = PoseStamped()
        goal.pose.header.frame_id = 'map'
        goal.pose.header.stamp = self.get_clock().now().to_msg()
        goal.pose.pose.position.x = x
        goal.pose.pose.position.y = y
        goal.pose.pose.orientation.z, goal.pose.pose.orientation.w = yaw_to_quaternion(yaw)

        start = time.time()
        future = self.client.send_goal_async(goal)
        rclpy.spin_until_future_complete(self, future)
        handle = future.result()
        if not handle.accepted:
            return 'REJECTED', 0.0
        self.active_goal = handle
        result = handle.get_result_async()
        while rclpy.ok() and not result.done():
            rclpy.spin_once(self, timeout_sec=0.2)
            if time.time() - start > GOAL_TIMEOUT:
                self.get_logger().warn('Too slow: canceling the goal')
                rclpy.spin_until_future_complete(self, handle.cancel_goal_async())
                rclpy.spin_until_future_complete(self, result, timeout_sec=5.0)
                break
        self.active_goal = None
        status = result.result().status if result.done() else GoalStatus.STATUS_CANCELED
        return result_name(status), round(time.time() - start, 1)


def save(runs):
    folder = os.environ.get('COURSE_LAB_DIR', '.')
    path = os.path.join(folder, 'c3_lab2_results.csv')
    with open(path, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['goal', 'x', 'y', 'yaw', 'result', 'time_s'])
        writer.writeheader()
        writer.writerows(runs)
    return path


def main(args=None):
    rclpy.init(args=args, signal_handler_options=SignalHandlerOptions.NO)
    argv = remove_ros_args(sys.argv)
    goals = [tuple(float(v) for v in argv[1:4])] if len(argv) >= 4 else GOALS
    node = NavigateLab()
    runs = []
    try:
        if not node.wait(lambda: node.map is not None, 30.0):
            node.get_logger().error('No /map: is Nav2 running with your map?')
            return
        # The initial pose comes FIRST: Nav2 cannot finish starting (the planner and its
        # costmap need the map -> odom transform) until AMCL knows where the robot is.
        if not node.set_initial_pose(*START):
            node.get_logger().error('AMCL did not answer: is Nav2 running?')
            return
        node.get_logger().info('Waiting for Nav2 to be active ...')
        node.client.wait_for_server()
        node.wait_for_nav2()
        for i, (x, y, yaw) in enumerate(goals, start=1):
            free, cell = node.check_goal(x, y)
            if not free:
                node.get_logger().warn(f'Goal {i} ({x}, {y}) is on cell {cell}: not free, skipped')
                runs.append({'goal': i, 'x': x, 'y': y, 'yaw': yaw,
                             'result': 'SKIPPED', 'time_s': 0.0})
                continue
            node.get_logger().info(f'Goal {i}: x={x} y={y} yaw={yaw} (cell {cell}, free)')
            result, seconds = node.navigate(x, y, yaw)
            node.get_logger().info(f'Goal {i}: {result} in {seconds} s')
            runs.append({'goal': i, 'x': x, 'y': y, 'yaw': yaw,
                         'result': result, 'time_s': seconds})
    except KeyboardInterrupt:
        node.get_logger().info('Stopped by Ctrl-C')
        if node.active_goal is not None:          # never leave Nav2 driving without us
            rclpy.spin_until_future_complete(node, node.active_goal.cancel_goal_async(),
                                             timeout_sec=3.0)
    if runs:
        s = summarize(runs)
        print(f"goals {s['goals']}, succeeded {s['succeeded']}, failed {s['failed']}, "
              f"success rate {100 * s['success_rate']:.0f} %, "
              f"mean time {s['mean_time_s']:.1f} s", flush=True)
        print(f'Results saved in {save(runs)}', flush=True)
    node.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()
