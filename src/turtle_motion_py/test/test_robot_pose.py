# ros2_robotics_course — test/test_robot_pose.py
# Unit tests of the pose math used by the RoboCleaner (no ROS needed).
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
import math

from turtle_motion_py.robot_pose import (
    RobotPose, get_distance, normalize_angle, go_to_goal_speeds, inside_margins)


def test_distance_3_4_5():
    assert get_distance(RobotPose(1, 1), RobotPose(4, 5)) == 5.0


def test_normalize_angle_takes_the_short_way():
    # from 170 deg to -170 deg is +20 deg, not -340 deg
    err = normalize_angle(math.radians(-170) - math.radians(170))
    assert math.isclose(math.degrees(err), 20.0, abs_tol=1e-9)


def test_go_to_goal_heading_error_is_wrapped():
    pose = RobotPose(5.0, 5.0, math.radians(170))
    goal = RobotPose(1.0, 4.9)   # almost straight behind-left: about 180 deg
    _, w, _, heading = go_to_goal_speeds(pose, goal)
    assert abs(heading) <= math.pi
    assert w > 0          # turn left the short way (about +11 deg)


def test_go_to_goal_p_control():
    v, w, d, heading = go_to_goal_speeds(RobotPose(0, 0, 0), RobotPose(3, 0), 1.0, 4.0)
    assert (v, w, d, heading) == (3.0, 0.0, 3.0, 0.0)


def test_spiral_stops_at_the_first_margin():
    assert inside_margins(RobotPose(5, 5))
    assert not inside_margins(RobotPose(10.6, 5))   # x out, y still in: stop
    assert not inside_margins(RobotPose(5, 0.4))
