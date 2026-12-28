# ros2_robotics_course — robot_dynamics_py/setup.py
# Build and install rules of the robot dynamics package.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
from glob import glob

from setuptools import setup

package_name = 'robot_dynamics_py'

setup(
    name=package_name,
    version='1.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', glob('launch/*.launch.py')),
        ('share/' + package_name + '/urdf', glob('urdf/*.xacro')),
        ('share/' + package_name + '/worlds', glob('worlds/*.sdf')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Anis Koubaa',
    maintainer_email='anis.koubaa@gmail.com',
    description='A small dynamic model of a wheeled robot',
    license='CC-BY-NC-SA-4.0',
    extras_require={'test': ['pytest']},
    entry_points={
        'console_scripts': [
            'run_model = robot_dynamics_py.run_model:main',
            'closed_loop = robot_dynamics_py.closed_loop:main',
            'open_loop = robot_dynamics_py.open_loop:main',
            'robot_sim = robot_dynamics_py.robot_sim:main',
        ],
    },
)
