# ros2_robotics_course — test/test_sensor_math.py
# Unit tests: quaternion to yaw, valid ranges, and sectors (an empty sector is UNKNOWN).
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
import math

from robot_sensors_py.sensor_math import (
    is_valid_range, sector_min, sector_text, yaw_from_quaternion)


def test_yaw_of_a_90_degree_turn():
    s = math.sin(math.radians(45))
    assert math.isclose(math.degrees(yaw_from_quaternion(0, 0, s, s)), 90.0)


def test_invalid_ranges():
    assert not is_valid_range(float('nan'), 0.12, 3.5)
    assert not is_valid_range(float('inf'), 0.12, 3.5)
    assert not is_valid_range(0.01, 0.12, 3.5)
    assert is_valid_range(1.0, 0.12, 3.5)


def scan(value):
    # 360 beams, one per degree, starting straight ahead (like the TurtleBot3)
    return [value] * 360, 0.0, math.radians(1.0)


def test_front_sector_min():
    ranges, a0, inc = scan(2.0)
    ranges[5] = 0.8            # 5 deg to the left
    assert sector_min(ranges, a0, inc, 0.12, 3.5, -15, 15) == 0.8


def test_sector_without_valid_beam_is_unknown_not_free():
    for bad in (float('nan'), float('inf'), 0.01):
        ranges, a0, inc = scan(bad)
        assert sector_min(ranges, a0, inc, 0.12, 3.5, -15, 15) is None


def test_back_sector_crosses_180():
    ranges, a0, inc = scan(3.0)
    ranges[178] = 0.5          # behind, slightly left
    ranges[183] = 0.4          # behind, slightly right (-177 deg)
    assert sector_min(ranges, a0, inc, 0.12, 3.5, 165, -165) == 0.4


def test_sector_text_keeps_clear_and_unknown_apart():
    ranges, a0, inc = scan(float('inf'))
    assert sector_text(ranges, a0, inc, 0.12, 3.5, -15, 15) == 'clear (> 3.5 m)'
    ranges, a0, inc = scan(float('nan'))
    assert sector_text(ranges, a0, inc, 0.12, 3.5, -15, 15) == 'unknown'
    ranges, a0, inc = scan(1.234)
    assert sector_text(ranges, a0, inc, 0.12, 3.5, -15, 15) == '1.23 m'
