# ros2_robotics_course — nav2_goals_py/nav_metrics.py
# Watch every NavigateToPose goal and record its result, time, distance and recoveries.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 run nav2_goals_py nav_metrics --ros-args -p use_sim_time:=true
#
# It only listens: to the action status topic, the action feedback topic and /odom.
# So it measures goals sent from RViz, from go_to_goal or from waypoints alike.
# Every finished goal becomes one line of ~/nav_metrics.csv; Ctrl-C prints the summary.
import csv
import os

from action_msgs.msg import GoalStatusArray
from nav2_goals_py.metrics import FINAL_STATUS, STATUS_EXECUTING, step_length, summarize
from nav2_msgs.action import NavigateToPose
from nav_msgs.msg import Odometry
import rclpy
from rclpy.node import Node
from rclpy.signals import SignalHandlerOptions


class NavMetrics(Node):

    def __init__(self):
        super().__init__('nav_metrics')
        path = self.declare_parameter('file', '~/nav_metrics.csv').value
        self.path = os.path.expanduser(path)
        self.goals = {}          # goal id -> {'start', 'distance', 'recoveries'}
        self.runs = []           # finished goals
        self.last_xy = None

        self.create_subscription(GoalStatusArray, '/navigate_to_pose/_action/status',
                                 self.on_status, 10)
        self.create_subscription(NavigateToPose.Impl.FeedbackMessage,
                                 '/navigate_to_pose/_action/feedback', self.on_feedback, 10)
        self.create_subscription(Odometry, '/odom', self.on_odom, 10)
        self.get_logger().info(f'Recording navigation goals to {path}')

    def now(self):
        return self.get_clock().now().nanoseconds * 1e-9

    def on_odom(self, msg):
        xy = (msg.pose.pose.position.x, msg.pose.pose.position.y)
        d = step_length(self.last_xy, xy)
        self.last_xy = xy
        for g in self.goals.values():          # the distance counts for the active goal
            g['distance'] += d

    def on_feedback(self, msg):
        g = self.goals.get(bytes(msg.goal_id.uuid))
        if g:
            g['recoveries'] = msg.feedback.number_of_recoveries

    def on_status(self, msg):
        for s in msg.status_list:
            gid = bytes(s.goal_info.goal_id.uuid)
            if s.status == STATUS_EXECUTING and gid not in self.goals:
                self.goals[gid] = {'start': self.now(), 'distance': 0.0, 'recoveries': 0}
                self.get_logger().info(f'Goal {len(self.runs) + 1} started')
            elif s.status in FINAL_STATUS and gid in self.goals:
                g = self.goals.pop(gid)
                run = {'goal': len(self.runs) + 1,
                       'result': FINAL_STATUS[s.status],
                       'time_s': round(self.now() - g['start'], 1),
                       'distance_m': round(g['distance'], 2),
                       'recoveries': g['recoveries']}
                self.runs.append(run)
                self.write(run)
                self.get_logger().info(
                    f"Goal {run['goal']}: {run['result']} in {run['time_s']} s, "
                    f"{run['distance_m']} m, {run['recoveries']} recoveries")

    def write(self, run):
        new_file = not os.path.exists(self.path)
        with open(self.path, 'a', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=list(run))
            if new_file:
                writer.writeheader()
            writer.writerow(run)

    def report(self):
        s = summarize(self.runs)
        print(f"goals {s['goals']}, succeeded {s['succeeded']}, failed {s['failed']}, "
              f"success rate {100 * s['success_rate']:.0f} %, "
              f"mean time {s['mean_time_s']:.1f} s", flush=True)


def main(args=None):
    # Keep ROS alive after Ctrl-C, so the summary can still be printed.
    rclpy.init(args=args, signal_handler_options=SignalHandlerOptions.NO)
    node = NavMetrics()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.report()
    node.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()
