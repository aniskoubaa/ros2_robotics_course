# ros2_robotics_course — tf2_examples_py/setup.py
# Installs the TF2 examples of course 3, module 1.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
from glob import glob

from setuptools import setup

package_name = 'tf2_examples_py'

setup(
    name=package_name,
    version='1.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', glob('launch/*.launch.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Anis Koubaa',
    maintainer_email='anis.koubaa@gmail.com',
    description='TF2 examples in Python (course 3, module 1)',
    license='CC-BY-NC-SA-4.0',
    extras_require={'test': ['pytest']},
    entry_points={
        'console_scripts': [
            'static_broadcaster = tf2_examples_py.static_broadcaster:main',
            'dynamic_broadcaster = tf2_examples_py.dynamic_broadcaster:main',
            'point_listener = tf2_examples_py.point_listener:main',
            'rpy_quaternion = tf2_examples_py.rpy_quaternion:main',
            'turtle_broadcaster = tf2_examples_py.turtle_broadcaster:main',
            'turtle_follower = tf2_examples_py.turtle_follower:main',
        ],
    },
)
