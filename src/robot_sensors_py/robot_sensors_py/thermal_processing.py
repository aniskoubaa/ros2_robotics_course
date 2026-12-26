# ros2_robotics_course — robot_sensors_py/thermal_processing.py
# Lesson 4f: thermal images with NumPy and OpenCV: Celsius, hot spots, false color, overlay.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
# No ROS in this file, so it can be tested with plain pytest.
import cv2
import numpy as np

from robot_sensors_py.image_filters import clean_mask


def to_celsius(raw, resolution=0.01):
    """16-bit radiometric image (steps of `resolution` kelvin) -> degrees Celsius."""
    return raw.astype(np.float32) * resolution - 273.15


def hot_spots(celsius, threshold=40.0, min_area=20):
    """Regions hotter than `threshold`: a list of (max_temp, cx, cy, area), hottest first."""
    mask = np.uint8(celsius > threshold) * 255
    mask = clean_mask(mask, 3)
    contours, _ = cv2.findContours(
        mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    spots = []
    for c in contours:
        area = cv2.contourArea(c)
        if area < min_area:
            continue                   # too small: noise
        x, y, w, h = cv2.boundingRect(c)
        inside = np.zeros_like(mask)
        cv2.drawContours(inside, [c], -1, 255, -1)
        hottest = float(celsius[inside > 0].max())
        cx, cy = x + w // 2, y + h // 2
        spots.append((hottest, cx, cy, area))
    return sorted(spots, reverse=True)


def colorize(celsius, low=20.0, high=60.0):
    """False color with a FIXED range: the same temperature keeps the same color."""
    scaled = (np.clip(celsius, low, high) - low) / (high - low) * 255.0
    return cv2.applyColorMap(scaled.astype(np.uint8), cv2.COLORMAP_INFERNO)


def overlay(rgb, color, alpha=0.4):
    """Blend the false-color image over the RGB image (same size, aligned cameras)."""
    color = cv2.resize(color, (rgb.shape[1], rgb.shape[0]))
    return cv2.addWeighted(rgb, 1.0 - alpha, color, alpha, 0)
