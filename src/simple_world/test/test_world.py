# Check the world file: the parts, and the inertia of the box.
import os
import xml.etree.ElementTree as ET

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = ET.parse(os.path.join(HERE, '..', 'worlds', 'my_world.sdf')).getroot().find('world')


def size(model, part):
    return WORLD.find(f"model[@name='{model}']/link/{part}/geometry/box/size").text


def test_the_parts():
    assert [m.get('name') for m in WORLD.findall('model')] == ['floor', 'wall', 'box']
    assert WORLD.find("model[@name='box']/static") is None


@pytest.mark.parametrize('model', ['wall', 'box'])
def test_we_see_what_we_touch(model):
    assert size(model, 'collision') == size(model, 'visual')


def test_inertia_of_the_box():
    inertial = WORLD.find("model[@name='box']/link/inertial")
    side = float(size('box', 'collision').split()[0])
    for axis in ('ixx', 'iyy', 'izz'):
        value = float(inertial.find(f'inertia/{axis}').text)
        assert value == pytest.approx(float(inertial.find('mass').text) * side ** 2 / 6)
