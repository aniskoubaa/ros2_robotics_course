# ros2_robotics_course — behavior_trees/launch/nav_with_bt.launch.py
# Nav2 on the simulated TurtleBot3 with a behavior tree of this package (module 8).
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 launch behavior_trees nav_with_bt.launch.py tree:=replan_by_distance
#   ros2 launch behavior_trees nav_with_bt.launch.py tree:=recovery_subtree rviz:=false
#
# tree:= is a file name of behavior_trees/ without .xml. It replaces the parameter
# default_nav_to_pose_bt_xml of bt_navigator; everything else is the normal Nav2.
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution


def generate_launch_description():
    trees = os.path.join(get_package_share_directory('behavior_trees'), 'behavior_trees')
    navigation = os.path.join(
        get_package_share_directory('nav2_goals_py'), 'launch', 'navigation.launch.py')
    tree_file = PathJoinSubstitution([trees, [LaunchConfiguration('tree'), '.xml']])

    return LaunchDescription([
        DeclareLaunchArgument('tree', default_value='recovery_subtree'),
        DeclareLaunchArgument('rviz', default_value='true'),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(navigation),
            launch_arguments={'bt': tree_file,
                              'rviz': LaunchConfiguration('rviz')}.items()),
    ])
