from setuptools import find_packages, setup

package_name = 'simple_pid'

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
    description='Live coding: a PID controller holds a drone at 10 meters.',
    license='CC-BY-NC-SA-4.0',
    extras_require={'test': ['pytest']},
    entry_points={'console_scripts': [
        'pid = simple_pid.pid:main',
        'drone = simple_pid.drone:main',
    ]},
)
