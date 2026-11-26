# ros2_robotics_course — nav2_goals_py/metrics.py
# Pure functions for measuring navigation runs: no ROS here, so they are easy to test.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
import math

# action_msgs/GoalStatus values
STATUS_EXECUTING = 2
STATUS_SUCCEEDED = 4
STATUS_CANCELED = 5
STATUS_ABORTED = 6
FINAL_STATUS = {STATUS_SUCCEEDED: 'SUCCEEDED',
                STATUS_CANCELED: 'CANCELED',
                STATUS_ABORTED: 'ABORTED'}


def step_length(previous, current):
    """Distance in metres between two (x, y) points; 0 for the first point."""
    if previous is None:
        return 0.0
    return math.hypot(current[0] - previous[0], current[1] - previous[1])


def summarize(runs):
    """
    Summary of a list of runs; each run is a dict with 'result', 'time_s' and 'distance_m'.

    Returns goals, succeeded, failed, success_rate (0..1), mean_time_s of the successful runs.
    """
    goals = len(runs)
    ok = [r for r in runs if r['result'] == 'SUCCEEDED']
    return {
        'goals': goals,
        'succeeded': len(ok),
        'failed': goals - len(ok),
        'success_rate': len(ok) / goals if goals else 0.0,
        'mean_time_s': sum(r['time_s'] for r in ok) / len(ok) if ok else 0.0,
    }
