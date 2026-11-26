# ros2_robotics_course — riotu_description/test/test_model.py
# The robot files are valid, and the Gazebo plugin numbers equal the URDF geometry.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
import os
import shutil
import subprocess
import sys

import pytest
import yaml

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PKG)
from riotu_description import model_check as mc  # noqa: E402

URDF = os.path.join(PKG, 'urdf')
XACRO_MAIN = os.path.join(URDF, 'riotu_robot.urdf.xacro')
PLAIN = os.path.join(URDF, 'riotu_robot.urdf')
BRIDGE = os.path.join(PKG, 'config', 'bridge.yaml')

LINKS_M3 = {'chassis', 'left_wheel_link', 'right_wheel_link',
            'riotu_camera_link', 'riotu_lidar_link'}
JOINTS = {'left_wheel_joint': 'continuous', 'right_wheel_joint': 'continuous',
          'camera_joint': 'fixed', 'riotu_lidar_joint': 'fixed'}


def check_urdf(text, tmp_path):
    exe = shutil.which('check_urdf')
    if exe is None:
        pytest.skip('check_urdf is not installed')
    f = tmp_path / 'robot.urdf'
    f.write_text(text)
    return subprocess.run([exe, str(f)], capture_output=True, text=True, timeout=30)


@pytest.mark.parametrize('name, root', [('my_robot.urdf', 'base_link'),
                                        ('wheel_test.urdf', 'base_link'),
                                        ('riotu_robot.urdf', 'chassis'),
                                        ('riotu_robot.urdf.xacro', 'chassis')])
def test_check_urdf_accepts_every_model(name, root, tmp_path):
    r = check_urdf(mc.expand(os.path.join(URDF, name)), tmp_path)
    assert r.returncode == 0, r.stdout + r.stderr
    assert f'root Link: {root}' in r.stdout


def test_revolute_without_limits_is_refused(tmp_path):
    # Lesson 2c: a revolute joint needs <limit>; a wheel should be continuous.
    r = check_urdf(open(os.path.join(URDF, 'wheel_test_revolute.urdf')).read(), tmp_path)
    assert r.returncode != 0
    assert 'does not specify limits' in r.stdout + r.stderr


def test_xacro_leaves_no_macros():
    text = mc.expand(XACRO_MAIN)
    assert 'xacro:' not in text and '${' not in text


def test_links_and_joints_of_the_plain_urdf():
    root = mc.parse(mc.expand(PLAIN))
    assert set(mc.links(root)) == LINKS_M3
    assert mc.joints(root) == JOINTS


def test_plain_urdf_and_xacro_have_the_same_wheels():
    plain = mc.wheel_geometry(mc.parse(mc.expand(PLAIN)))
    xacro = mc.wheel_geometry(mc.parse(mc.expand(XACRO_MAIN)))
    assert plain == pytest.approx(xacro)
    assert xacro == pytest.approx({'wheel_separation': 0.30, 'wheel_radius': 0.1})


def test_drive_plugin_matches_the_wheels():
    # The review's item 9: the old plugin said 0.27 m and 0.0762 m.
    root = mc.parse(mc.expand(XACRO_MAIN))
    drive = mc.drive_params(root)
    assert float(drive['wheel_separation']) == pytest.approx(0.30)
    assert float(drive['wheel_radius']) == pytest.approx(0.1)
    assert mc.problems(root) == []


def test_wider_wheels_move_the_plugin_too(tmp_path):
    # Lesson 4b: change wheel_y once, and the joints and the plugin both follow.
    core = open(os.path.join(URDF, 'robot_core.xacro')).read()
    wide = core.replace('name="wheel_y"         value="0.15"', 'name="wheel_y" value="0.18"')
    assert wide != core
    (tmp_path / 'robot_core.xacro').write_text(wide)
    main = tmp_path / 'robot.urdf.xacro'
    main.write_text('<robot name="wide" xmlns:xacro="http://www.ros.org/wiki/xacro">'
                    f'<xacro:include filename="{tmp_path}/robot_core.xacro"/></robot>')
    root = mc.parse(mc.expand(str(main)))
    assert mc.wheel_geometry(root)['wheel_separation'] == pytest.approx(0.36)
    assert float(mc.drive_params(root)['wheel_separation']) == pytest.approx(0.36)
    assert mc.problems(root) == []


def test_bridge_carries_every_model_topic():
    root = mc.parse(mc.expand(XACRO_MAIN))
    with open(BRIDGE) as f:
        entries = yaml.safe_load(f)
    assert mc.bridge_problems(root, entries) == []
    cmd = [e for e in entries if e['ros_topic_name'] == 'cmd_vel'][0]
    assert cmd['ros_type_name'] == 'geometry_msgs/msg/TwistStamped'


def test_check_model_reports_a_wrong_plugin(tmp_path):
    text = mc.expand(XACRO_MAIN).replace('<wheel_separation>0.3</wheel_separation>',
                                         '<wheel_separation>0.27</wheel_separation>')
    assert '0.27' in text
    found = mc.problems(mc.parse(text))
    assert any('wheel_separation' in p for p in found)
