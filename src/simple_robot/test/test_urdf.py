# ros2_robotics_course: simple_robot/test/test_urdf.py
# Check the finished robot: the tree, the inertia values, and the numbers of the drive plugin.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
import math
import os
import subprocess
import xml.etree.ElementTree as ET

FILE = os.path.join(os.path.dirname(__file__), '..', 'urdf', 'simple_robot.urdf')
ROBOT = ET.parse(FILE).getroot()


def link(name):
    return ROBOT.find(f"link[@name='{name}']")


def values(name):
    inertia = link(name).find('inertial/inertia').attrib
    return [float(inertia[k]) for k in ('ixx', 'iyy', 'izz')]


def test_check_urdf():
    out = subprocess.run(['check_urdf', FILE], capture_output=True, text=True)
    assert out.returncode == 0
    assert 'root Link: base_link has 3 child(ren)' in out.stdout


def test_inertia_of_the_box():
    m = float(link('base_link').find('inertial/mass').get('value'))
    a, b, c = map(float, link('base_link').find('collision/geometry/box').get('size').split())
    want = [m / 12 * (b * b + c * c), m / 12 * (a * a + c * c), m / 12 * (a * a + b * b)]
    assert all(math.isclose(x, y, rel_tol=0.02) for x, y in zip(values('base_link'), want))


def test_inertia_of_the_wheels():
    for name in ('wheel_left', 'wheel_right'):
        m = float(link(name).find('inertial/mass').get('value'))
        size = link(name).find('collision/geometry/cylinder').attrib
        r, h = float(size['radius']), float(size['length'])
        side = m / 12 * (3 * r * r + h * h)
        want = [side, m * r * r / 2, side]
        assert all(math.isclose(x, y, rel_tol=0.02) for x, y in zip(values(name), want))


def test_visual_and_collision_are_equal():
    for name in ('base_link', 'wheel_left', 'wheel_right', 'caster'):
        shapes = [ET.tostring(link(name).find(f'{k}/geometry')).split() for k in ('visual', 'collision')]
        assert shapes[0] == shapes[1]


def test_plugin_has_the_same_kinematics():
    plugin = ROBOT.find('gazebo/plugin')
    y = [float(ROBOT.find(f"joint[@name='wheel_{s}_joint']/origin").get('xyz').split()[1])
         for s in ('left', 'right')]
    radius = float(link('wheel_left').find('collision/geometry/cylinder').get('radius'))
    assert math.isclose(float(plugin.find('wheel_separation').text), y[0] - y[1])
    assert math.isclose(float(plugin.find('wheel_radius').text), radius)
