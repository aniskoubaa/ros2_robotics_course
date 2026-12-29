"""Test the lanes with the simulated turtle of test_mover, without ROS."""
import math

import pytest
from simple_turtle.clean import clean, next_lane, to_corner
from test_mover import FakeTurtle


def test_rotate_right():
    turtle = FakeTurtle()
    turtle.rotate(270, -0.5)
    assert math.degrees(turtle.theta) == pytest.approx(90, abs=1.0)


def test_to_corner():
    turtle = FakeTurtle()
    to_corner(turtle)
    assert (turtle.x, turtle.y) == pytest.approx((1.0, 1.0), abs=0.15)
    assert math.degrees(turtle.theta) == pytest.approx(0.0, abs=2.0)


@pytest.mark.parametrize('speed', [0.5, -0.5])
def test_next_lane(speed):
    turtle = FakeTurtle()
    next_lane(turtle, 1.5, speed)
    assert turtle.y - 5.54 == pytest.approx(math.copysign(1.5, speed), abs=0.05)
    assert abs(math.degrees(turtle.theta)) == pytest.approx(180, abs=2.0)


def test_clean_leaves_no_gap_and_stays_in_the_window():
    turtle = FakeTurtle()
    to_corner(turtle)
    path = []
    send = turtle.send

    def record(forward, turn):
        path.append((turtle.x, turtle.y))
        send(forward, turn)
    turtle.send = record
    clean(turtle, 12, 0.9)
    assert all(0.0 < value < 11.0 for point in path for value in point)
    for column in range(2, 10):
        heights = sorted(y for x, y in path if abs(x - column) < 0.01)
        assert len(heights) >= 12
        assert max(b - a for a, b in zip(heights, heights[1:])) < 1.0
