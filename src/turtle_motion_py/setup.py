# ros2_robotics_course — turtle_motion_py/setup.py
# Build and install rules of the turtlesim motion package.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
from setuptools import setup

package_name = 'turtle_motion_py'

setup(
    name=package_name,
    version='1.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Anis Koubaa',
    maintainer_email='anis.koubaa@gmail.com',
    description='Moving the turtlesim robot and PID control (course 2, modules 1 and 5)',
    license='CC-BY-NC-SA-4.0',
    extras_require={'test': ['pytest']},
    entry_points={
        'console_scripts': [
            'mover = turtle_motion_py.mover:main',
            'mover_timed = turtle_motion_py.mover_timed:main',
            'pose_reader = turtle_motion_py.pose_reader:main',
            'move_rotate = turtle_motion_py.robot_cleaner:main_move_rotate',
            'go_to_goal = turtle_motion_py.robot_cleaner:main_go_to_goal',
            'spiral = turtle_motion_py.robot_cleaner:main_spiral',
            'grid = turtle_motion_py.robot_cleaner:main_grid',
            'drone_altitude = turtle_motion_py.drone_altitude:main',
            'pid_altitude = turtle_motion_py.pid_altitude:main',
        ],
    },
)
