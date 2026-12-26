# ros2_robotics_course — diff_drive_driver_py/setup.py
# Build and install rules of the robot driver package.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
from glob import glob

from setuptools import setup

package_name = 'diff_drive_driver_py'

setup(
    name=package_name,
    version='1.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', glob('launch/*.launch.py')),
        ('share/' + package_name + '/config', glob('config/*.yaml')),
        ('share/' + package_name + '/urdf', glob('urdf/*.urdf')),
        ('share/' + package_name + '/rviz', glob('rviz/*.rviz')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Anis Koubaa',
    maintainer_email='anis.koubaa@gmail.com',
    description='A ROS 2 driver for one motor and for a differential drive robot',
    license='CC-BY-NC-SA-4.0',
    extras_require={'test': ['pytest']},
    entry_points={
        'console_scripts': [
            'motor_driver = diff_drive_driver_py.motor_driver:main',
            'diff_drive_driver = diff_drive_driver_py.diff_drive_driver:main',
            'sim_board = diff_drive_driver_py.sim_board:main',
        ],
    },
)
