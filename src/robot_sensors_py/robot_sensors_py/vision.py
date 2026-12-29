# ros2_robotics_course — robot_sensors_py/vision.py
# Lesson "Color Filtering with HSV": color filtering and contours with OpenCV, without ROS.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   BGR image -> HSV -> inRange mask -> largest contour -> center (cx, cy)
import cv2
import numpy as np

# OpenCV hue goes from 0 to 179. Red sits at BOTH ends, so red needs two ranges.
COLOR_RANGES = {
    'red': [((0, 120, 70), (10, 255, 255)), ((170, 120, 70), (179, 255, 255))],
    'green': [((50, 100, 100), (70, 255, 255))],
    'blue': [((100, 120, 60), (130, 255, 255))],
}


def color_mask(frame, color='red'):
    """Black and white image: white where the pixel has the color."""
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    mask = None
    for low, high in COLOR_RANGES[color]:
        part = cv2.inRange(hsv, np.array(low), np.array(high))
        mask = part if mask is None else cv2.bitwise_or(mask, part)
    return mask


def largest_blob(mask, min_area=50.0):
    """Center (cx, cy) and enclosing circle of the biggest white region, or None."""
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return None
    c = max(contours, key=cv2.contourArea)
    M = cv2.moments(c)
    if cv2.contourArea(c) < min_area or M['m00'] == 0:
        return None            # too small: probably noise
    cx = int(M['m10'] / M['m00'])
    cy = int(M['m01'] / M['m00'])
    (u, v), radius = cv2.minEnclosingCircle(c)
    return {'cx': cx, 'cy': cy, 'center': (int(u), int(v)), 'radius': int(radius),
            'area': cv2.contourArea(c)}


def where_in_image(cx, width):
    """Say left, center or right: the first step from a pixel to a robot decision."""
    if cx < width / 3:
        return 'left'
    if cx > 2 * width / 3:
        return 'right'
    return 'center'
