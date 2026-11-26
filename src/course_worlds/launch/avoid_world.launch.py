# ros2_robotics_course — course_worlds/launch/avoid_world.launch.py
# TurtleBot3 Burger in the avoid arena: tb3_world.launch.py with world:=avoid_arena.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.

"""TurtleBot3 Burger in the avoid arena: tb3_world.launch.py with world:=avoid_arena.

    ros2 launch course_worlds avoid_world.launch.py               # Gazebo window
    ros2 launch course_worlds avoid_world.launch.py gui:=false    # no window
    ros2 launch course_worlds avoid_world.launch.py rviz:=true    # also RViz
"""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration


def generate_launch_description():
    here = get_package_share_directory('course_worlds')
    return LaunchDescription([
        DeclareLaunchArgument('gui', default_value='true'),
        DeclareLaunchArgument('rviz', default_value='false'),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(here, 'launch', 'tb3_world.launch.py')),
            launch_arguments={'world': 'avoid_arena',
                              'gui': LaunchConfiguration('gui'),
                              'rviz': LaunchConfiguration('rviz')}.items()),
    ])
