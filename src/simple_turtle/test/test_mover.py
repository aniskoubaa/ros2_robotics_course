"""Test move, rotate and triangle with a simulated turtle, without ROS."""
import math
from types import SimpleNamespace

import pytest
from simple_turtle.draw import triangle
from simple_turtle.mover import Mover

DT = 0.016


class FakeTurtle(Mover):
    """The real methods, with a turtle that is only four numbers."""

    def __init__(self):
        self.x, self.y, self.theta = 5.54, 5.54, 0.0
        self.forward = self.turn = 0.0

    def send(self, forward, turn):
        self.forward, self.turn = forward, turn

    def new_pose(self):
        self.theta += self.turn * DT
        self.theta = math.atan2(math.sin(self.theta), math.cos(self.theta))
        self.x += self.forward * math.cos(self.theta) * DT
        self.y += self.forward * math.sin(self.theta) * DT
        return SimpleNamespace(x=self.x, y=self.y, theta=self.theta,
                               linear_velocity=self.forward, angular_velocity=self.turn)


def test_move():
    turtle = FakeTurtle()
    turtle.move(2.0)
    assert turtle.x == pytest.approx(7.54, abs=0.04)
    assert turtle.forward == 0.0


@pytest.mark.parametrize('degrees', [30, 120, 240, 360])
def test_rotate_across_the_jump(degrees):
    turtle = FakeTurtle()
    turtle.theta = math.radians(150)
    turtle.rotate(degrees)
    error = (math.degrees(turtle.theta) - 150 - degrees + 180) % 360 - 180
    assert abs(error) < 1.0
    assert turtle.turn == 0.0


def test_triangle_ends_at_the_start():
    turtle = FakeTurtle()
    triangle(turtle, 4.0)
    assert math.hypot(turtle.x - 5.54, turtle.y - 5.54) < 0.15
