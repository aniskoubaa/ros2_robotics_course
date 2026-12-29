# ros2_robotics_course — robot_sensors_py/depth_processing.py
# Lessons on depth images and point clouds:
# Depth images with NumPy, OpenCV and Open3D: meters, holes,
# the closest obstacle ahead, 3D points, and removing the floor.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
# No ROS in this file, so it can be tested with plain pytest.
# Open3D:  sudo apt install python3-open3d   (or pip install open3d)
import cv2
import numpy as np


def to_meters(depth, encoding='16UC1'):
    """A depth array in meters, float32, with NaN where there is no measurement."""
    if encoding == '16UC1':
        depth = cv2.medianBlur(depth, 5)           # removes isolated spikes and holes
        meters = depth.astype(np.float32) / 1000.0
    else:                                          # 32FC1 is already in meters
        meters = depth.astype(np.float32)
    meters[~(meters > 0)] = np.nan                 # 0 and NaN: no measurement
    return meters


def closest_ahead(meters, box, percentile=5):
    """Distance of the closest obstacle inside box = (row0, row1, col0, col1).

    The 5th percentile, not the minimum: one noisy pixel cannot stop the robot.
    None when the window has no measurement at all.
    """
    r0, r1, c0, c1 = box
    window = meters[r0:r1, c0:c1]
    if np.all(np.isnan(window)):
        return None
    return float(np.nanpercentile(window, percentile))


def to_points(meters, fx, fy, cx, cy):
    """Every valid pixel as a 3D point (X right, Y down, Z ahead), an N x 3 array."""
    v, u = np.indices(meters.shape)
    Z = meters
    X = (u - cx) * Z / fx
    Y = (v - cy) * Z / fy
    points = np.stack([X, Y, Z], axis=-1).reshape(-1, 3)
    return points[~np.isnan(points[:, 2])]


def remove_floor(points, voxel=0.02, distance=0.01):
    """Open3D: thin the cloud, find the largest plane (the floor), keep the rest."""
    import open3d as o3d
    cloud = o3d.geometry.PointCloud()
    cloud.points = o3d.utility.Vector3dVector(points)
    cloud = cloud.voxel_down_sample(voxel_size=voxel)
    plane, inliers = cloud.segment_plane(distance_threshold=distance,
                                         ransac_n=3, num_iterations=200)
    obstacles = cloud.select_by_index(inliers, invert=True)
    return np.asarray(obstacles.points), plane
