# ros2_robotics_course — nav2_goals_py/test/test_metrics.py
# The pure parts: quaternions and run summaries.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
import math

from nav2_goals_py.metrics import step_length, summarize
from nav2_goals_py.poses import quaternion_to_yaw, yaw_to_quaternion


def test_yaw_round_trip():
    for yaw in (0.0, 0.5, 1.57, -2.0, 3.0):
        assert math.isclose(quaternion_to_yaw(yaw_to_quaternion(yaw)), yaw, abs_tol=1e-9)


def test_quarter_turn_quaternion():
    q = yaw_to_quaternion(math.pi / 2)
    assert math.isclose(q.z, math.sqrt(0.5)) and math.isclose(q.w, math.sqrt(0.5))


def test_step_length():
    assert step_length(None, (1.0, 1.0)) == 0.0
    assert math.isclose(step_length((0.0, 0.0), (3.0, 4.0)), 5.0)


def test_summarize():
    runs = [{'result': 'SUCCEEDED', 'time_s': 10.0, 'distance_m': 2.0},
            {'result': 'ABORTED', 'time_s': 30.0, 'distance_m': 1.0},
            {'result': 'SUCCEEDED', 'time_s': 20.0, 'distance_m': 3.0}]
    s = summarize(runs)
    assert s['goals'] == 3 and s['succeeded'] == 2 and s['failed'] == 1
    assert math.isclose(s['success_rate'], 2 / 3)
    assert math.isclose(s['mean_time_s'], 15.0)
    assert summarize([])['success_rate'] == 0.0
