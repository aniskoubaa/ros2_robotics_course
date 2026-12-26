# ros2_robotics_course — test/test_protocol_and_wheels.py
# The serial lines and the wheel math, without ROS and without a serial port.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
import math

from diff_drive_driver_py.protocol import (decode_speeds, decode_ticks, encode_speeds,
                                           encode_ticks)
from diff_drive_driver_py.wheels import limit_speeds, ticks_per_wheel_turn, ticks_to_angle
import pytest


def test_command_line():
    assert encode_speeds(10.0) == b'M 10.00\n'
    assert encode_speeds(-2.5, 3.0) == b'M -2.50 3.00\n'
    assert decode_speeds('M -2.50 3.00') == [-2.5, 3.0]


def test_answer_line():
    assert encode_ticks(5230, [132, -7]) == b'E 5230 132 -7\n'
    assert decode_ticks('E 5230 132 -7') == (5230, [132, -7])


@pytest.mark.parametrize('line', ['', 'M', 'M x', '10.00', 'E 12 3'])
def test_damaged_command_is_ignored(line):
    assert decode_speeds(line) is None


@pytest.mark.parametrize('line', ['', 'E', 'E 12', 'E 12 a', 'M 1 2'])
def test_damaged_answer_is_ignored(line):
    assert decode_ticks(line) is None


def test_one_wheel_turn():
    turn = ticks_per_wheel_turn(44, 30)
    assert turn == 1320
    assert ticks_to_angle(turn, turn) == pytest.approx(2 * math.pi)


def test_limit_keeps_the_path():
    left, right = limit_speeds(20.0, 40.0, 20.0)
    assert (left, right) == (10.0, 20.0)                  # same ratio: same circle
    assert limit_speeds(5.0, -8.0, 20.0) == (5.0, -8.0)   # below the limit: no change
