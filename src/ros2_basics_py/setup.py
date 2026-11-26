# ros2_robotics_course — ros2_basics_py/setup.py
# Builds the Python package of course 1 and lists its executables.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
from glob import glob
import os

from setuptools import find_packages, setup

package_name = 'ros2_basics_py'

setup(
    name=package_name,
    version='1.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        # Install all launch files (lesson 9a) and parameter files (lesson 6e).
        (os.path.join('share', package_name, 'launch'),
            glob(os.path.join('launch', '*launch.[pxy][yma]*'))),
        (os.path.join('share', package_name, 'config'),
            glob(os.path.join('config', '*.yaml'))),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Anis Koubaa',
    maintainer_email='anis.koubaa@gmail.com',
    description='ROS 2 Foundations in Python: talker and listener, IoT sensor '
                'publisher and subscriber, services and clients, parameters, '
                'launch files.',
    license='CC-BY-NC-SA-4.0',
    extras_require={'test': ['pytest']},
    entry_points={
        'console_scripts': [
            # executable name = package.module:function
            'hello_world = ros2_basics_py.hello_world:main',
            'talker = ros2_basics_py.talker:main',
            'listener = ros2_basics_py.listener:main',
            'param_talker = ros2_basics_py.param_talker:main',
            'iot_publisher = ros2_basics_py.iot_publisher:main',
            'iot_subscriber = ros2_basics_py.iot_subscriber:main',
            'add_two_ints_server = ros2_basics_py.add_two_ints_server:main',
            'add_two_ints_client = ros2_basics_py.add_two_ints_client:main',
            'add_two_ints_loop_client = ros2_basics_py.add_two_ints_loop_client:main',
            'rectangle_server = ros2_basics_py.rectangle_server:main',
            'rectangle_client = ros2_basics_py.rectangle_client:main',
        ],
    },
)
