# ros2_robotics_course — course_labs/c3_lab2_monitor.py
# Course 3, Lab 2: measure a live navigation run (success, time, distance, recoveries).
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 run course_labs c3_lab2_monitor            # until 3 goals have ended (max 300 s)
#   ros2 run course_labs c3_lab2_monitor 5 600      # until 5 goals have ended (max 600 s)
#
# The monitor does not trust your program: it listens to Nav2 itself (the status and
# feedback topics of the navigate_to_pose action) and to /odom. For every goal it
# records the result, the time, the distance driven and the recoveries. The summary is
# printed and saved in $COURSE_LAB_DIR (default: the current folder) as
# c3_lab2_run_<time>.txt. The lab is complete when every goal SUCCEEDED in less than 60 s.
import math
import os
import sys
import time

from action_msgs.msg import GoalStatusArray
from nav2_msgs.action import NavigateToPose
from nav_msgs.msg import Odometry
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node

FINAL = {4: 'SUCCEEDED', 5: 'CANCELED', 6: 'ABORTED'}
EXECUTING = 2
MAX_GOAL_TIME = 60.0                # s


class LabMonitor(Node):

    def __init__(self, goals_expected):
        super().__init__('c3_lab2_monitor')
        self.goals_expected = goals_expected
        self.active = {}            # goal id -> {'start', 'distance', 'recoveries'}
        self.runs = []
        self.last_xy = None
        self.create_subscription(GoalStatusArray, '/navigate_to_pose/_action/status',
                                 self.on_status, 10)
        self.create_subscription(NavigateToPose.Impl.FeedbackMessage,
                                 '/navigate_to_pose/_action/feedback', self.on_feedback, 10)
        self.create_subscription(Odometry, '/odom', self.on_odom, 10)

    def on_odom(self, msg):
        xy = (msg.pose.pose.position.x, msg.pose.pose.position.y)
        if self.last_xy is not None:
            step = math.hypot(xy[0] - self.last_xy[0], xy[1] - self.last_xy[1])
            for g in self.active.values():
                g['distance'] += step
        self.last_xy = xy

    def on_feedback(self, msg):
        g = self.active.get(bytes(msg.goal_id.uuid))
        if g:
            g['recoveries'] = msg.feedback.number_of_recoveries

    def on_status(self, msg):
        for s in msg.status_list:
            gid = bytes(s.goal_info.goal_id.uuid)
            if s.status == EXECUTING and gid not in self.active and gid not in self.seen():
                self.active[gid] = {'start': time.time(), 'distance': 0.0, 'recoveries': 0}
                self.get_logger().info(f'goal {len(self.runs) + len(self.active)} started')
            elif s.status in FINAL and gid in self.active:
                g = self.active.pop(gid)
                run = {'id': gid, 'goal': len(self.runs) + 1, 'result': FINAL[s.status],
                       'time_s': round(time.time() - g['start'], 1),
                       'distance_m': round(g['distance'], 2), 'recoveries': g['recoveries']}
                self.runs.append(run)
                self.get_logger().info(
                    f"goal {run['goal']}: {run['result']} in {run['time_s']} s, "
                    f"{run['distance_m']} m, {run['recoveries']} recoveries")

    def seen(self):
        return {r['id'] for r in self.runs}

    def finished(self):
        return len(self.runs) >= self.goals_expected

    def summary(self):
        lines = ['Course 3, Lab 2 — navigation monitor',
                 'date: ' + time.strftime('%Y-%m-%d %H:%M:%S'), '',
                 'goal  result      time (s)  distance (m)  recoveries']
        for r in self.runs:
            lines.append(f"{r['goal']:>4}  {r['result']:<10}  {r['time_s']:>8}  "
                         f"{r['distance_m']:>12}  {r['recoveries']:>10}")
        ok = [r for r in self.runs if r['result'] == 'SUCCEEDED']
        fast = [r for r in ok if r['time_s'] < MAX_GOAL_TIME]
        lines.append('')
        lines.append(f'succeeded {len(ok)} of {len(self.runs)}, '
                     f'under {MAX_GOAL_TIME:.0f} s: {len(fast)}')
        if ok:
            mean = sum(r['time_s'] for r in ok) / len(ok)
            lines.append(f'mean time of the successful goals: {mean:.1f} s')
        complete = (len(self.runs) >= self.goals_expected and len(fast) == len(self.runs))
        lines.append('LAB 2 COMPLETE' if complete else
                     'NOT COMPLETE: every goal must succeed in less than 60 s')
        return '\n'.join(lines)


def main(args=None):
    rclpy.init(args=args)
    argv = rclpy.utilities.remove_ros_args(sys.argv)
    goals = int(argv[1]) if len(argv) > 1 else 3
    limit = float(argv[2]) if len(argv) > 2 else 300.0
    node = LabMonitor(goals)
    node.get_logger().info(f'waiting for {goals} navigation goals (at most {limit:.0f} s) ...')
    end = time.time() + limit
    try:
        while rclpy.ok() and not node.finished() and time.time() < end:
            rclpy.spin_once(node, timeout_sec=0.2)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    text = node.summary()
    print(text, flush=True)
    folder = os.environ.get('COURSE_LAB_DIR', '.')
    path = os.path.join(folder, 'c3_lab2_run_' + time.strftime('%H%M%S') + '.txt')
    with open(path, 'w') as f:
        f.write(text + '\n')
    print(f'saved: {path}', flush=True)
    node.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()
