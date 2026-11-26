# ros2_robotics_course — nav2_goals_py/setup.py
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
from glob import glob

from setuptools import setup

package_name = 'nav2_goals_py'

setup(
    name=package_name,
    version='1.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', glob('launch/*.launch.py')),
        ('share/' + package_name + '/maps', glob('maps/*')),
        ('share/' + package_name + '/config', glob('config/*.config')),
        ('share/' + package_name + '/rviz', glob('rviz/*.rviz')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Anis Koubaa',
    maintainer_email='anis.koubaa@gmail.com',
    description='SLAM and Nav2 on TurtleBot3: initial pose, goals, waypoints, run metrics',
    license='CC-BY-NC-SA-4.0',
    extras_require={'test': ['pytest']},
    entry_points={
        'console_scripts': [
            'set_initial_pose = nav2_goals_py.set_initial_pose:main',
            'go_to_goal = nav2_goals_py.go_to_goal:main',
            'waypoints = nav2_goals_py.waypoints:main',
            'nav_metrics = nav2_goals_py.nav_metrics:main',
            'mapping_tour = nav2_goals_py.mapping_tour:main',
        ],
    },
)
