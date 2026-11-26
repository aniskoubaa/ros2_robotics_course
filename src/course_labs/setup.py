# ros2_robotics_course — course_labs/setup.py
# Lab starters: every module in course_labs/ that defines main() becomes an executable
# with the same name, so each lab can add files without editing this file.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
import os
from glob import glob
from setuptools import setup

package_name = 'course_labs'
here = os.path.dirname(os.path.abspath(__file__))


def lab_executables():
    scripts = []
    for path in sorted(glob(os.path.join(here, package_name, '*.py'))):
        name = os.path.splitext(os.path.basename(path))[0]
        if name.startswith('_'):
            continue
        with open(path) as f:
            if '\ndef main(' in f.read():
                scripts.append(f'{name} = {package_name}.{name}:main')
    return scripts


setup(
    name=package_name,
    version='1.0.0',
    # The reference solutions are kept in a private instructor copy; build them only if present.
    packages=[package_name] + ([package_name + '.solutions']
                               if os.path.isdir(os.path.join(package_name, 'solutions')) else []),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Anis Koubaa',
    maintainer_email='anis.koubaa@gmail.com',
    description='Lab starters, monitors and checks of the ROS 2 robotics course',
    license='CC-BY-NC-SA-4.0',
    extras_require={'test': ['pytest']},
    entry_points={'console_scripts': lab_executables()},
)
