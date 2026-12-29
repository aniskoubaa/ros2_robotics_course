# ros2_robotics_course — robot_sensors_py/camera_math.py
# Lessons "RGB, Depth and Thermal Cameras":
# The small math of cameras: pixel bytes, the pinhole model,
# depth pixels and stereo depth, thermal pixels.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
# No ROS in this file, so it can be tested with plain pytest.
import math
import struct

import numpy as np


def pixel_offset(row, col, step, bytes_per_pixel):
    """Index of the first byte of pixel (row, col) in Image.data.

    One row is `step` bytes long, so row r starts at r * step.
    """
    return row * step + col * bytes_per_pixel


def depth16_to_meters(low, high):
    """One 16UC1 depth pixel (little-endian: low byte first) in meters.

    The value is in millimeters. 0 means "no measurement": we return None.
    """
    mm = low + 256 * high
    if mm == 0:
        return None
    return mm / 1000.0


def project(X, Z, fx, cx):
    """Pinhole model: the pixel column u of a point X meters right, Z meters ahead."""
    return fx * X / Z + cx


def back_project(u, Z, fx, cx):
    """Inverse: from pixel column u and its depth Z back to X in meters."""
    return (u - cx) * Z / fx


def stereo_depth(fx, baseline, disparity):
    """Depth from two cameras: Z = fx * B / d (d in pixels, B in meters)."""
    if disparity <= 0:
        return None            # no shift: the point is too far, or no match
    return fx * baseline / disparity


def depth_at(data, step, row, col, encoding, is_bigendian=0):
    """Depth in meters of pixel (row, col), or None when there is no measurement.

    16UC1: unsigned 16-bit millimeters, 0 = no data.
    32FC1: 32-bit float meters, NaN or 0 = no data.
    """
    if encoding == '16UC1':
        i = pixel_offset(row, col, step, 2)
        low, high = data[i], data[i + 1]
        if is_bigendian:
            low, high = high, low
        return depth16_to_meters(low, high)
    if encoding == '32FC1':
        i = pixel_offset(row, col, step, 4)
        order = '>' if is_bigendian else '<'
        z = struct.unpack_from(order + 'f', bytes(data[i:i + 4]))[0]
        return z if math.isfinite(z) and z > 0 else None
    raise ValueError(f'not a depth encoding: {encoding}')


def thermal_to_celsius(value, resolution=0.01):
    """A 16-bit thermal pixel in degrees Celsius.

    The pixel counts steps of `resolution` kelvin (0.01 K by default in Gazebo):
    30000 -> 300.00 K -> 26.85 C.
    """
    return value * resolution - 273.15


def hottest_pixel(data, width, height, step, is_bigendian=0):
    """(value, row, col) of the largest pixel of a mono16 image."""
    img = np.frombuffer(bytes(data), dtype='>u2' if is_bigendian else '<u2')
    img = img.reshape(height, step // 2)[:, :width]
    row, col = np.unravel_index(np.argmax(img), img.shape)
    return int(img[row, col]), int(row), int(col)
