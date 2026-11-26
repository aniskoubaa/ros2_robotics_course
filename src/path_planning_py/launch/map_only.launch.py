# ros2_robotics_course — path_planning_py/launch/map_only.launch.py
# Serve a saved map on /map and open RViz to compare the planners (lesson 7b).
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 launch path_planning_py map_only.launch.py               # the TurtleBot3 world map
#   ros2 launch path_planning_py map_only.launch.py map:=$HOME/map.yaml rviz:=false
#
# No simulator and no Nav2: only map_server (a lifecycle node, so a lifecycle manager
# configures and activates it) and RViz.
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    default_map = os.path.join(
        get_package_share_directory('nav2_goals_py'), 'maps', 'tb3_world.yaml')
    rviz_config = os.path.join(
        get_package_share_directory('path_planning_py'), 'rviz', 'planners.rviz')

    return LaunchDescription([
        DeclareLaunchArgument('map', default_value=default_map),
        DeclareLaunchArgument('rviz', default_value='true'),
        Node(package='nav2_map_server', executable='map_server', name='map_server',
             parameters=[{'yaml_filename': LaunchConfiguration('map')}]),
        Node(package='nav2_lifecycle_manager', executable='lifecycle_manager',
             name='lifecycle_manager_map',
             parameters=[{'autostart': True, 'node_names': ['map_server']}]),
        Node(package='rviz2', executable='rviz2', name='rviz2',
             arguments=['-d', rviz_config],
             condition=IfCondition(LaunchConfiguration('rviz'))),
    ])
