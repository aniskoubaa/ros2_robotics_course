"""Test the functions with a simulated robot, without ROS."""
import pytest
from simple_gyro import turner as module
from simple_gyro.turner import Turner

DT = 0.005


class FakeRobot(Turner):
    """The real methods, with a robot that is only a few numbers."""

    def __init__(self):
        self.time = self.angle = self.offset = self.heading = 0.0
        self.speed = 0.0

    def send(self, speed):
        self.speed = speed

    def turn_rate(self):
        self.time += DT
        rate = self.speed * 180 / 3.14159
        self.heading += rate * DT
        return rate + module.REST_ERROR - self.offset


@pytest.mark.parametrize('degrees', [30, 90, 200])
def test_a_perfect_gyro_turns_the_angle(degrees, monkeypatch):
    monkeypatch.setattr(module, 'REST_ERROR', 0.0)
    robot = FakeRobot()
    robot.turn(degrees)
    assert robot.heading == pytest.approx(degrees, abs=0.3)
    assert robot.speed == 0.0


def test_the_rest_error_stops_the_robot_too_early():
    robot = FakeRobot()
    robot.turn(90)
    assert robot.heading == pytest.approx(90 * 17.19 / 20.19, abs=0.3)


def test_the_offset_repairs_the_angle():
    robot = FakeRobot()
    robot.measure_offset()
    assert robot.offset == pytest.approx(3.0)
    robot.turn(90)
    assert robot.heading == pytest.approx(90, abs=0.3)
