from types import SimpleNamespace

import pytest
from simple_tb3.drive import Driver


def test_distance_is_the_long_side_of_the_triangle():
    robot = SimpleNamespace(place=SimpleNamespace(x=1.3, y=2.4))
    start = SimpleNamespace(x=1.0, y=2.0)
    assert Driver.distance_driven(robot, start) == pytest.approx(0.5)


def test_on_odom_keeps_the_position():
    place = SimpleNamespace(x=1.0, y=0.0)
    robot = SimpleNamespace(place=None)
    pose = SimpleNamespace(pose=SimpleNamespace(position=place))
    Driver.on_odom(robot, SimpleNamespace(pose=pose))
    assert robot.place is place
