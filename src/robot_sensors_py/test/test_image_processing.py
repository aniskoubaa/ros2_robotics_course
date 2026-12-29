# ros2_robotics_course — test/test_image_processing.py
# Unit tests of "Computer Vision" on synthetic images: filters, depth, thermal processing.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
import math

import cv2
import numpy as np
import pytest

from robot_sensors_py.depth_processing import closest_ahead, remove_floor, to_meters, to_points
from robot_sensors_py.image_filters import clean_mask, denoise, edges, find_circles
from robot_sensors_py.thermal_processing import colorize, hot_spots, overlay, to_celsius


def test_median_removes_a_salt_dot_mean_does_not():
    img = np.full((9, 9), 10, np.uint8)
    img[4, 4] = 90
    assert denoise(img, 'median', 3)[4, 4] == 10
    assert denoise(img, 'mean', 3)[4, 4] == 19          # (8 * 10 + 90) / 9 = 18.9


def test_opening_removes_dots_and_keeps_the_ball():
    mask = np.zeros((100, 100), np.uint8)
    cv2.circle(mask, (50, 50), 20, 255, -1)
    mask[5, 5] = mask[90, 10] = 255                     # two noise dots
    clean = clean_mask(mask)
    assert clean[5, 5] == 0 and clean[90, 10] == 0
    assert clean[50, 50] == 255


def test_edges_on_a_step():
    img = np.zeros((60, 60, 3), np.uint8)
    img[:, 30:] = 200
    e = edges(img)
    assert e[30, 28:33].max() == 255                    # an edge at the step
    assert e[30, 5] == 0 and e[30, 55] == 0             # flat regions: no edge


def test_hough_finds_the_ball():
    img = np.full((240, 320, 3), 128, np.uint8)
    cv2.circle(img, (160, 120), 40, (0, 0, 255), -1)
    x, y, r = find_circles(img)[0]
    assert abs(x - 160) <= 3 and abs(y - 120) <= 3 and abs(r - 40) <= 4


def test_depth_to_meters_marks_holes_as_nan():
    d = np.full((20, 20), 1500, np.uint16)
    d[0:3, 0:3] = 0                                     # a hole bigger than the median window
    m = to_meters(d)
    assert np.isnan(m[0, 0]) and math.isclose(m[10, 10], 1.5)


def test_closest_ahead_ignores_one_noisy_pixel():
    m = np.full((100, 100), 2.0, np.float32)
    m[50, 50] = 0.1                                     # one bad pixel
    m[60:70, 40:60] = 0.8                               # a real box
    assert math.isclose(closest_ahead(m, (40, 80, 30, 70)), 0.8, abs_tol=1e-6)
    m[:] = np.nan
    assert closest_ahead(m, (40, 80, 30, 70)) is None


def test_to_points_center_pixel_is_straight_ahead():
    m = np.full((5, 5), 2.0, np.float32)
    p = to_points(m, 500.0, 500.0, 2.0, 2.0)
    assert p.shape == (25, 3)
    assert np.allclose(p[12], [0.0, 0.0, 2.0])


def test_remove_floor_keeps_the_box():
    pytest.importorskip('open3d')
    rng = np.random.default_rng(0)
    floor = np.column_stack([rng.uniform(-1, 1, 3000), np.full(3000, 0.3),
                             rng.uniform(0.5, 3, 3000)])
    box = np.column_stack([rng.uniform(-0.1, 0.1, 300), rng.uniform(0.0, 0.29, 300),
                           rng.uniform(1.0, 1.2, 300)])
    obstacles, plane = remove_floor(np.vstack([floor, box]))
    assert abs(abs(plane[1]) - 1.0) < 0.01               # the plane is horizontal (y = 0.3)
    assert len(obstacles) > 0
    assert np.all(obstacles[:, 1] < 0.29)                # only the box is left


def test_to_celsius():
    raw = np.array([[29815, 31015]], np.uint16)
    assert np.allclose(to_celsius(raw), [[25.0, 37.0]])


def test_hot_spots_finds_the_hot_cable():
    t = np.full((120, 160), 25.0, np.float32)
    t[40:50, 100:110] = 70.0                            # a hot connection
    t[5, 5] = 80.0                                      # one hot noise pixel
    spots = hot_spots(t, 40.0)
    assert len(spots) == 1
    temp, cx, cy, area = spots[0]
    assert temp == 70.0 and abs(cx - 104) <= 1 and abs(cy - 44) <= 1


def test_colorize_uses_a_fixed_range():
    a = colorize(np.full((2, 2), 30.0, np.float32))
    b = colorize(np.array([[30.0, 59.0], [30.0, 30.0]], np.float32))
    assert (a[0, 0] == b[0, 0]).all()                   # 30 C keeps its color


def test_overlay_resizes_to_the_rgb_image():
    rgb = np.zeros((480, 640, 3), np.uint8)
    color = np.full((120, 160, 3), 255, np.uint8)
    out = overlay(rgb, color, 0.4)
    assert out.shape == rgb.shape and out[0, 0, 0] == 102
