# ros2_robotics_course — nav2_goals_py/go_to_goal.py
# Send one NavigateToPose goal to Nav2, print the feedback, and report the result.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 run nav2_goals_py go_to_goal 1.45 -0.05 0.0     # x y yaw (map frame, metres, radians)
#
# This is the "Nav2 Goal" button of RViz, in code (lessons 5b, 6b and 8b):
#   goal     -> the pose we want to reach
#   feedback -> distance remaining, time spent, recoveries, every second or so
#   result   -> SUCCEEDED, ABORTED or CANCELED
import sys
import time

from action_msgs.msg import GoalStatus
from lifecycle_msgs.srv import GetState
from nav2_goals_py.poses import make_pose
from nav2_msgs.action import NavigateToPose
import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node
from rclpy.signals import SignalHandlerOptions
from rclpy.utilities import remove_ros_args

STATUS_NAMES = {GoalStatus.STATUS_SUCCEEDED: 'SUCCEEDED',
                GoalStatus.STATUS_ABORTED: 'ABORTED',
                GoalStatus.STATUS_CANCELED: 'CANCELED'}


class GoalSender(Node):

    def __init__(self):
        super().__init__('go_to_goal')
        self.client = ActionClient(self, NavigateToPose, 'navigate_to_pose')
        self.last_print = 0.0
        self.status = None
        self.goal_handle = None

    def send(self, x, y, yaw):
        self.get_logger().info('Waiting for the navigate_to_pose action server...')
        self.client.wait_for_server()
        self.wait_until_active()

        goal = NavigateToPose.Goal()
        goal.pose = make_pose(x, y, yaw, self.get_clock().now().to_msg())
        self.get_logger().info(f'Sending goal: x={x:.2f} y={y:.2f} yaw={yaw:.2f}')
        future = self.client.send_goal_async(goal, feedback_callback=self.on_feedback)
        future.add_done_callback(self.on_accepted)

    def wait_until_active(self):
        # Nav2 servers are lifecycle nodes (lesson 6b): bt_navigator rejects goals until
        # it is 'active'. Ask its state once per second.
        client = self.create_client(GetState, '/bt_navigator/get_state')
        client.wait_for_service()
        while rclpy.ok():
            future = client.call_async(GetState.Request())
            rclpy.spin_until_future_complete(self, future)
            if future.result().current_state.label == 'active':
                return
            self.get_logger().info('bt_navigator is not active yet...')
            time.sleep(1.0)

    def on_accepted(self, future):
        handle = future.result()
        if not handle.accepted:
            self.get_logger().error('Goal rejected')
            self.status = GoalStatus.STATUS_ABORTED
            return
        self.get_logger().info('Goal accepted')
        self.goal_handle = handle
        handle.get_result_async().add_done_callback(self.on_result)

    def on_feedback(self, msg):
        fb = msg.feedback
        seconds = fb.navigation_time.sec + fb.navigation_time.nanosec * 1e-9
        if seconds - self.last_print >= 1.0:        # one line per second is enough
            self.last_print = seconds
            self.get_logger().info(
                f'distance remaining {fb.distance_remaining:.2f} m, '
                f'time {seconds:.0f} s, recoveries {fb.number_of_recoveries}')

    def cancel(self):
        # Ctrl-C: cancel the goal, so Nav2 stops the robot.
        if self.goal_handle is not None and self.status is None:
            self.get_logger().info('Canceling the goal')
            future = self.goal_handle.cancel_goal_async()
            rclpy.spin_until_future_complete(self, future, timeout_sec=3.0)

    def on_result(self, future):
        self.status = future.result().status
        self.get_logger().info(f'Result: {STATUS_NAMES.get(self.status, self.status)}')


def main(args=None):
    # Keep ROS alive after Ctrl-C, so the goal can still be canceled.
    rclpy.init(args=args, signal_handler_options=SignalHandlerOptions.NO)
    argv = remove_ros_args(sys.argv)               # the words after the program name
    x = float(argv[1]) if len(argv) > 1 else 1.45
    y = float(argv[2]) if len(argv) > 2 else -0.05
    yaw = float(argv[3]) if len(argv) > 3 else 0.0

    node = GoalSender()
    try:
        node.send(x, y, yaw)
        while rclpy.ok() and node.status is None:
            rclpy.spin_once(node, timeout_sec=0.5)
    except KeyboardInterrupt:
        node.cancel()
    ok = node.status == GoalStatus.STATUS_SUCCEEDED
    node.destroy_node()
    rclpy.try_shutdown()
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
