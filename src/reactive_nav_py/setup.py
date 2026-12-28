# ros2_robotics_course — reactive_nav_py/setup.py
# Course 2, module 7: reactive obstacle avoidance on TurtleBot3.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
from setuptools import find_packages, setup

package_name = 'reactive_nav_py'

setup(
    name=package_name,
    version='1.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml', 'README.md']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Anis Koubaa',
    maintainer_email='anis.koubaa@gmail.com',
    description='Course 2, module 7: reactive obstacle avoidance on TurtleBot3.',
    license='CC-BY-NC-SA-4.0',
    extras_require={'test': ['pytest']},
    entry_points={
        'console_scripts': [
            'obstacle_avoider = reactive_nav_py.obstacle_avoider:main',
            'fake_scan = reactive_nav_py.fake_scan:main',
            'scan_decision = reactive_nav_py.scan_decision:main',
        ],
    },
)
