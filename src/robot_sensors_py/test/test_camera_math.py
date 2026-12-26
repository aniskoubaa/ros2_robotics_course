# ros2_robotics_course — test/test_camera_math.py
# Unit tests: pixel bytes, the pinhole model, depth pixels, stereo depth, thermal (2f-2h).
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
import math
import struct

from robot_sensors_py.camera_math import (
    back_project, depth16_to_meters, depth_at, hottest_pixel, pixel_offset, project,
    stereo_depth, thermal_to_celsius)


def test_center_pixel_of_a_640x480_rgb8_image():
    # step = 640 * 3 = 1920; center (240, 320) starts at 240 * 1920 + 320 * 3
    assert pixel_offset(240, 320, 1920, 3) == 461760


def test_depth16_is_millimeters_low_byte_first():
    assert depth16_to_meters(208, 7) == 2.0
    assert depth16_to_meters(220, 5) == 1.5


def test_depth16_zero_is_no_measurement():
    assert depth16_to_meters(0, 0) is None


def test_project_and_back():
    u = project(0.2, 2.0, 500.0, 320.0)
    assert math.isclose(u, 370.0)
    assert math.isclose(back_project(u, 2.0, 500.0, 320.0), 0.2)


def test_stereo_depth():
    assert math.isclose(stereo_depth(500.0, 0.12, 30.0), 2.0)
    assert stereo_depth(500.0, 0.12, 0.0) is None


def test_depth_at_16uc1_and_zero():
    data = [208, 7, 0, 0]                 # 2000 mm, then 0
    assert depth_at(data, 4, 0, 0, '16UC1') == 2.0
    assert depth_at(data, 4, 0, 1, '16UC1') is None


def test_depth_at_32fc1():
    data = list(struct.pack('<ff', 1.25, float('nan')))
    assert depth_at(data, 8, 0, 0, '32FC1') == 1.25
    assert depth_at(data, 8, 0, 1, '32FC1') is None


def test_thermal_to_celsius():
    assert math.isclose(thermal_to_celsius(30000), 26.85)
    assert math.isclose(thermal_to_celsius(31015), 37.0)


def test_hottest_pixel_mono16():
    values = [29000, 29500, 31015, 29100]          # a 2 x 2 image, row by row
    data = list(struct.pack('<4H', *values))
    assert hottest_pixel(data, 2, 2, 4) == (31015, 1, 0)
