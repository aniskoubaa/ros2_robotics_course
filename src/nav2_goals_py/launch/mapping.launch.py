# ros2_robotics_course — nav2_goals_py/launch/mapping.launch.py
# SLAM with Cartographer on the simulated TurtleBot3 (lesson 5b).
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
# The same as the lesson command
#   ros2 launch turtlebot3_cartographer cartographer.launch.py use_sim_time:=True
# with a smaller RViz window (the TurtleBot3 layout, side panels hidden) and a switch for it:
#   ros2 launch nav2_goals_py mapping.launch.py               # RViz opens
#   ros2 launch nav2_goals_py mapping.launch.py rviz:=false   # no window
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    cartographer = get_package_share_directory('turtlebot3_cartographer')
    rviz_config = os.path.join(get_package_share_directory('nav2_goals_py'),
                               'rviz', 'mapping.rviz')

    slam = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(cartographer, 'launch', 'cartographer.launch.py')),
        launch_arguments={'use_sim_time': 'True', 'use_rviz': 'false'}.items())

    return LaunchDescription([
        DeclareLaunchArgument('rviz', default_value='true', description='Open RViz'),
        slam,
        Node(package='rviz2', executable='rviz2', name='rviz2',
             arguments=['-d', rviz_config],
             parameters=[{'use_sim_time': True}],
             condition=IfCondition(LaunchConfiguration('rviz'))),
    ])
