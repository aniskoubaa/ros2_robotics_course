# ros2_robotics_course — robot_sensors_py/setup.py
# Build and install rules of the robot sensors package.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
from glob import glob

from setuptools import setup

package_name = 'robot_sensors_py'

setup(
    name=package_name,
    version='1.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', glob('launch/*.launch.py')),
        ('share/' + package_name + '/models', glob('models/*.sdf')),
        ('share/' + package_name + '/config', glob('config/*.config') + glob('config/*.yaml')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Anis Koubaa',
    maintainer_email='anis.koubaa@gmail.com',
    description='Reading robot sensors: odometry, IMU, laser scan, camera color filter',
    license='CC-BY-NC-SA-4.0',
    extras_require={'test': ['pytest']},
    entry_points={
        'console_scripts': [
            'odom_reader = robot_sensors_py.odom_reader:main',
            'wheel_odometry = robot_sensors_py.wheel_odometry:main',
            'imu_reader = robot_sensors_py.imu_reader:main',
            'camera_reader = robot_sensors_py.camera_reader:main',
            'depth_reader = robot_sensors_py.depth_reader:main',
            'thermal_reader = robot_sensors_py.thermal_reader:main',
            'kalman_1d = robot_sensors_py.kalman_1d:main',
            'scan_info = robot_sensors_py.scan_info:main',
            'cloud_reader = robot_sensors_py.cloud_reader:main',
            'color_filter = robot_sensors_py.color_filter:main',
            'edge_detector = robot_sensors_py.edge_detector:main',
            'thermal_hotspots = robot_sensors_py.thermal_hotspots:main',
        ],
    },
)
