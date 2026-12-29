from setuptools import find_packages, setup

package_name = 'simple_kalman'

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
    description='Live coding: a Kalman filter in one dimension, wheels and GPS on a road.',
    license='CC-BY-NC-SA-4.0',
    extras_require={'test': ['pytest']},
    entry_points={'console_scripts': [
        'filter = simple_kalman.filter:main',
        'road = simple_kalman.road:main',
    ]},
)
