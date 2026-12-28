# ros2_robotics_course: simple_robot_control/test/test_robot.py
# Check that the URDF and controllers.yaml fit together, for both kinds of hardware.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
import math
import os
import re
import xml.etree.ElementTree as ET

import pytest
import xacro
import yaml

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
PLUGINS = {'mock': 'mock_components/GenericSystem', 'gazebo': 'gz_ros2_control/GazeboSimSystem'}
with open(os.path.join(HERE, 'config', 'controllers.yaml')) as f:
    CONFIG = yaml.safe_load(f)
DRIVE = CONFIG['diff_drive_controller']['ros__parameters']


def robot(hardware, tmp_path):
    """Read the xacro file from the source folder, so the test does not need an installed package."""
    with open(os.path.join(HERE, 'urdf', 'simple_robot.urdf.xacro')) as f:
        text = re.sub(r'\$\(find simple_robot_control\)', HERE, f.read())
    path = tmp_path / 'robot.xacro'
    path.write_text(text)
    return ET.fromstring(xacro.process_file(str(path), mappings={'hardware': hardware}).toxml())


@pytest.mark.parametrize('hardware', PLUGINS)
def test_one_hardware_plugin(hardware, tmp_path):
    plugins = robot(hardware, tmp_path).findall('ros2_control/hardware/plugin')
    assert [p.text for p in plugins] == [PLUGINS[hardware]]


def test_gazebo_plugin_only_in_gazebo(tmp_path):
    assert robot('mock', tmp_path).find('gazebo/plugin') is None
    plugin = robot('gazebo', tmp_path).find('gazebo/plugin')
    assert os.path.isfile(plugin.find('parameters').text)


@pytest.mark.parametrize('hardware', PLUGINS)
def test_the_wheels_have_the_same_names(hardware, tmp_path):
    r = robot(hardware, tmp_path)
    names = DRIVE['left_wheel_names'] + DRIVE['right_wheel_names']
    assert [j.get('name') for j in r.findall('ros2_control/joint')] == names
    for name in names:
        assert r.find(f"joint[@name='{name}']").get('type') == 'continuous'
        joint = r.find(f"ros2_control/joint[@name='{name}']")
        assert [i.get('name') for i in joint.findall('command_interface')] == ['velocity']
        assert [i.get('name') for i in joint.findall('state_interface')] == ['position', 'velocity']


def test_the_sizes_are_the_same(tmp_path):
    r = robot('mock', tmp_path)
    y = [float(r.find(f"joint[@name='wheel_{s}_joint']/origin").get('xyz').split()[1])
         for s in ('left', 'right')]
    radius = float(r.find("link[@name='wheel_left']/collision/geometry/cylinder").get('radius'))
    assert math.isclose(DRIVE['wheel_separation'], y[0] - y[1])
    assert math.isclose(DRIVE['wheel_radius'], radius)
