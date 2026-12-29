# ros2_robotics_course — robot_sensors_py/image_filters.py
# Lessons "OpenCV Filters" and "Edges and Circles":
# The most used OpenCV filters: blur, morphology, edges, circles.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
# No ROS in this file, so it can be tested with plain pytest.
import cv2
import numpy as np


def denoise(frame, method='median', k=5):
    """Smooth an image with a k x k window (k odd).

    'mean'     each pixel = the average of its window
    'gaussian' a weighted average: the center counts more
    'median'   the middle value of the window: removes salt-and-pepper dots
    """
    if method == 'mean':
        return cv2.blur(frame, (k, k))
    if method == 'gaussian':
        return cv2.GaussianBlur(frame, (k, k), 0)
    return cv2.medianBlur(frame, k)


def clean_mask(mask, k=5):
    """Opening removes small white dots, closing fills small black holes."""
    kernel = np.ones((k, k), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    return cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)


def edges(frame, low=50, high=150):
    """Canny edges of a BGR image: gray, blur, then Canny (white = edge)."""
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    gray = cv2.GaussianBlur(gray, (5, 5), 0)
    return cv2.Canny(gray, low, high)


def find_circles(frame, min_radius=10, max_radius=120):
    """Circles (x, y, r) found by the Hough transform, biggest first."""
    gray = cv2.medianBlur(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY), 5)
    found = cv2.HoughCircles(gray, cv2.HOUGH_GRADIENT, dp=1.2,
                             minDist=2 * min_radius, param1=100, param2=30,
                             minRadius=min_radius, maxRadius=max_radius)
    if found is None:
        return []
    circles = [tuple(int(round(v)) for v in c) for c in found[0]]
    return sorted(circles, key=lambda c: -c[2])
