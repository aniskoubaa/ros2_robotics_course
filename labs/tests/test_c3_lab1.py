# ros2_robotics_course — labs/tests/test_c3_lab1.py
# Course 3, Lab 1 checks: TODO 1-5 (frames), TODO 6 (lookup order), TODO 7 (sonar joint).
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ./course check c3_lab1                          # your code
#   COURSE_LAB_SOLUTIONS=1 ./course check c3_lab1   # the reference solution
import importlib
import math
import os
import re
import shutil
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, '..', '..')
LABS = os.path.join(REPO, 'src', 'course_labs', 'course_labs')
# Use the source tree, so the checks work before and without colcon build.
sys.path.insert(0, os.path.join(REPO, 'src', 'course_labs'))
SOLUTIONS = os.environ.get('COURSE_LAB_SOLUTIONS') == '1'
if SOLUTIONS:
    lab = importlib.import_module('course_labs.solutions.c3_lab1_frames')
    LOCATOR = os.path.join(LABS, 'solutions', 'c3_lab1_obstacle_locator.py')
    SONAR = os.path.join(LABS, 'solutions', 'c3_lab1_riotu_with_sonar.urdf.xacro')
else:
    lab = importlib.import_module('course_labs.c3_lab1_frames')
    LOCATOR = os.path.join(LABS, 'c3_lab1_obstacle_locator.py')
    SONAR = os.path.join(REPO, 'labs', 'c3_lab1', 'riotu_with_sonar.urdf.xacro')


def close(a, b, tol=1e-6):
    return all(abs(x - y) < tol for x, y in zip(a, b))


# ---- TODO 1 -----------------------------------------------------------------
def test_todo1_yaw_90_degrees():
    q = lab.yaw_to_quaternion(math.pi / 2)
    assert close(q, (0.0, 0.0, 0.7071068, 0.7071068)), \
        'yaw 90 deg -> (0, 0, sin 45 deg, cos 45 deg) = (0, 0, 0.707, 0.707)'


def test_todo1_no_rotation():
    assert close(lab.yaw_to_quaternion(0.0), (0.0, 0.0, 0.0, 1.0)), \
        'yaw 0 -> the identity quaternion (0, 0, 0, 1)'


# ---- TODO 2 -----------------------------------------------------------------
@pytest.mark.parametrize('deg', [-170.0, -90.0, -30.0, 0.0, 45.0, 120.0, 179.0])
def test_todo2_round_trip(deg):
    yaw = math.radians(deg)
    x, y, z, w = (0.0, 0.0, math.sin(yaw / 2), math.cos(yaw / 2))
    assert lab.quaternion_to_yaw(x, y, z, w) == pytest.approx(yaw), \
        f'the quaternion of {deg} deg must give back {deg} deg'


def test_todo2_tf2_echo_numbers():
    # lesson 1b: tf2_echo odom base_footprint printed z = 0.023, w = 1.000
    assert lab.quaternion_to_yaw(0.0, 0.0, 0.023, 1.0) == pytest.approx(0.046, abs=1e-3)


# ---- TODO 3 -----------------------------------------------------------------
def test_todo3_straight_ahead_and_left():
    assert close(lab.beam_to_point(2.0, 0.0), (2.0, 0.0)), 'angle 0: straight ahead, on +x'
    assert close(lab.beam_to_point(1.0, math.pi / 2), (0.0, 1.0)), 'angle +90 deg: left, +y'


def test_todo3_right_side():
    assert close(lab.beam_to_point(1.0, -math.pi / 4), (0.7071068, -0.7071068)), \
        'angle -45 deg: in front and to the right (y < 0)'


# ---- TODO 4 -----------------------------------------------------------------
def test_todo4_lesson_1a_worked_example():
    # robot at (2, 1), yaw 90 deg; the point (1.5, 0.5) of base_link is (1.5, 2.5) in map
    p = lab.transform_point_2d((1.5, 0.5), (2.0, 1.0), math.radians(90))
    assert close(p, (1.5, 2.5)), 'rotate first, then translate: expected (1.5, 2.5)'


def test_todo4_only_translation():
    assert close(lab.transform_point_2d((1.0, 0.0), (0.15, 0.0), 0.0), (1.15, 0.0)), \
        'the laser is 0.15 m in front of the chassis: (1, 0) -> (1.15, 0)'


def test_todo4_robot_facing_backwards():
    p = lab.transform_point_2d((1.0, 0.0), (0.0, 0.0), math.pi)
    assert close(p, (-1.0, 0.0)), 'a robot turned 180 deg sees its front point behind'


# ---- TODO 5 -----------------------------------------------------------------
def test_todo5_shortest_valid_beam():
    ranges = [3.0, 1.2, 0.8, 2.0]
    r, a = lab.closest_valid_beam(ranges, -1.0, 0.5, 0.1, 30.0)
    assert r == pytest.approx(0.8) and a == pytest.approx(0.0), \
        'beam 2 is the shortest: 0.8 m at angle -1.0 + 2 x 0.5 = 0.0 rad'


def test_todo5_skips_invalid_values():
    ranges = [float('nan'), 0.05, float('inf'), 40.0, 1.5]
    r, a = lab.closest_valid_beam(ranges, 0.0, 0.1, 0.1, 30.0)
    assert r == pytest.approx(1.5) and a == pytest.approx(0.4), \
        'NaN, inf, below range_min (0.05) and above range_max (40) are not obstacles'


def test_todo5_no_valid_beam_means_unknown():
    ranges = [float('nan'), float('inf'), 0.01]
    assert lab.closest_valid_beam(ranges, 0.0, 0.1, 0.1, 30.0) is None, \
        'no valid beam: return None ("unknown"), never a made-up distance'


# ---- TODO 6 -----------------------------------------------------------------
def test_todo6_lookup_order():
    code = open(LOCATOR).read()
    call = re.search(r'lookup_transform\(([^)]*)\)', code)
    assert call, 'the node must call self.buffer.lookup_transform(...)'
    args = [a.strip() for a in call.group(1).split(',')]
    assert 'TODO' not in call.group(1), 'TODO 6: replace TODO_target and TODO_source'
    assert args[0] in ("FIXED_FRAME", "'odom'"), \
        'the TARGET frame comes first: the frame you want the point in (odom)'
    assert args[1] == 'scan.header.frame_id', \
        'the SOURCE frame is second: the laser frame, from scan.header.frame_id'


# ---- TODO 7 -----------------------------------------------------------------
def _expand_sonar(tmp_path):
    if shutil.which('xacro') is None:
        pytest.skip('xacro is not installed: source /opt/ros/<distro>/setup.bash')
    r = subprocess.run(['xacro', SONAR], capture_output=True, text=True, timeout=60)
    if r.returncode != 0 and 'riotu_description' in r.stderr:
        pytest.skip('riotu_description not found: build the workspace and source it')
    assert r.returncode == 0, r.stderr
    out = tmp_path / 'sonar.urdf'
    out.write_text(r.stdout)
    return out


def test_todo7_check_urdf_accepts_the_model(tmp_path):
    urdf = _expand_sonar(tmp_path)
    if shutil.which('check_urdf') is None:
        pytest.skip('check_urdf is not installed')
    r = subprocess.run(['check_urdf', str(urdf)], capture_output=True, text=True, timeout=30)
    assert r.returncode == 0, \
        'TODO 7: check_urdf refuses the model. Is sonar_link attached by a joint?\n' + r.stdout
    assert 'sonar_link' in r.stdout


def test_todo7_sonar_joint_numbers(tmp_path):
    import xml.etree.ElementTree as ET
    root = ET.parse(_expand_sonar(tmp_path)).getroot()
    joints = {j.get('name'): j for j in root.findall('joint')}
    assert 'sonar_joint' in joints, 'TODO 7: add a joint named sonar_joint'
    j = joints['sonar_joint']
    assert j.get('type') == 'fixed', 'a sonar does not move: type="fixed"'
    assert j.find('parent').get('link') == 'base_link', 'parent: base_link (the body)'
    assert j.find('child').get('link') == 'sonar_link'
    xyz = [float(v) for v in j.find('origin').get('xyz').split()]
    rpy = [float(v) for v in j.find('origin').get('rpy').split()]
    assert close(xyz, (-0.2, 0.0, 0.05), 1e-6), 'origin xyz: back face -0.2, height 0.05'
    assert abs(abs(rpy[2]) - math.pi) < 0.01 and close(rpy[:2], (0.0, 0.0)), \
        'origin rpy: yaw = pi, so the sonar looks backwards'
