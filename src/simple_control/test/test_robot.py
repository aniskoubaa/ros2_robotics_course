# Check that robot.xacro and controllers.yaml fit together.
import os

import pytest
import xacro
import xml.etree.ElementTree as ET
import yaml

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
ROBOT = ET.fromstring(xacro.process_file(os.path.join(HERE, 'urdf', 'robot.xacro')).toxml())
with open(os.path.join(HERE, 'config', 'controllers.yaml')) as f:
    DRIVE = yaml.safe_load(f)['diff_drive_controller']['ros__parameters']


def test_the_wheels_have_the_same_names():
    names = DRIVE['left_wheel_names'] + DRIVE['right_wheel_names']
    assert [j.get('name') for j in ROBOT.findall('ros2_control/joint')] == names
    for name in names:
        assert ROBOT.find(f"joint[@name='{name}']").get('type') == 'continuous'


def test_the_sizes_are_the_same():
    y = [float(ROBOT.find(f"joint[@name='wheel_{s}_joint']/origin").get('xyz').split()[1])
         for s in ('left', 'right')]
    radius = float(ROBOT.find("link[@name='wheel_left']/collision/geometry/cylinder").get('radius'))
    assert DRIVE['wheel_separation'] == pytest.approx(y[0] - y[1])
    assert DRIVE['wheel_radius'] == pytest.approx(radius)
