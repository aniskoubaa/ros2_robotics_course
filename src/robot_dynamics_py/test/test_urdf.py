# ros2_robotics_course — test/test_urdf.py
# The Gazebo robot must have the same numbers as the Python model.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
import os
import xml.etree.ElementTree as ElementTree

import pytest
from robot_dynamics_py.diff_drive_robot import DiffDriveRobot
import xacro

URDF = os.path.join(os.path.dirname(__file__), '..', 'urdf', 'dynamics_robot.urdf.xacro')
RADIUS = 0.05      # m, of the wheels


def robot(**numbers):
    text = xacro.process_file(URDF, mappings={k: str(v) for k, v in numbers.items()}).toxml()
    return ElementTree.fromstring(text)


def test_same_numbers_as_the_python_model():
    model, urdf = DiffDriveRobot(), robot()
    base = urdf.find("link[@name='base_link']/inertial")
    assert float(base.find('mass').get('value')) == model.mass
    assert float(base.find('inertia').get('izz')) == model.inertia
    wheel = urdf.find("joint[@name='wheel_left_joint']")
    assert float(wheel.find('origin').get('xyz').split()[1]) == model.d
    effort = float(wheel.find('limit').get('effort'))
    assert effort / RADIUS == pytest.approx(model.max_wheel_force)
    damping = float(wheel.find('dynamics').get('damping'))
    assert 2 * damping / RADIUS ** 2 == pytest.approx(model.friction)


def test_the_inertia_is_possible_for_a_real_body():
    for inertia in robot().iter('inertia'):
        x, y, z = sorted(float(inertia.get(i)) for i in ('ixx', 'iyy', 'izz'))
        assert z <= x + y


def test_the_mass_is_an_argument():
    base = robot(mass=40.0).find("link[@name='base_link']/inertial")
    assert float(base.find('mass').get('value')) == 40.0
