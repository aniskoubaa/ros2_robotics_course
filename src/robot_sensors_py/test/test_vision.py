# ros2_robotics_course — test/test_vision.py
# Unit tests of the colour filter on a synthetic image (no camera, no ROS).
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
import cv2
import numpy as np

from robot_sensors_py.vision import color_mask, largest_blob, where_in_image


def image_with_ball(color_bgr, center):
    img = np.full((240, 320, 3), 128, dtype=np.uint8)       # grey background
    cv2.circle(img, center, 25, color_bgr, -1)
    return img


def test_red_ball_is_found_where_it_is():
    blob = largest_blob(color_mask(image_with_ball((0, 0, 255), (60, 120)), 'red'))
    assert blob is not None
    assert abs(blob['cx'] - 60) <= 1 and abs(blob['cy'] - 120) <= 1
    assert where_in_image(blob['cx'], 320) == 'left'


def test_green_ball_is_not_red():
    img = image_with_ball((0, 255, 0), (160, 120))
    assert largest_blob(color_mask(img, 'red')) is None
    blob = largest_blob(color_mask(img, 'green'))
    assert where_in_image(blob['cx'], 320) == 'centre'
