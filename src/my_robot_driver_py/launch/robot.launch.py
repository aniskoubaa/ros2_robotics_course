# ros2_robotics_course — my_robot_driver_py/launch/robot.launch.py
# Start the driver with the numbers of config/robot.yaml.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 launch my_robot_driver_py robot.launch.py
#   ros2 launch my_robot_driver_py robot.launch.py rviz:=true    # and see the robot and its path
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    share = get_package_share_directory('my_robot_driver_py')
    config = os.path.join(share, 'config', 'robot.yaml')        # noqa: F841   for TODO 9
    with open(os.path.join(share, 'urdf', 'robot.urdf')) as f:
        model = f.read()
    rviz = IfCondition(LaunchConfiguration('rviz'))

    return LaunchDescription([
        DeclareLaunchArgument('rviz', default_value='false',
                              description='Show the robot and its path in RViz'),
        # TODO 9: start the executable 'driver' of this package, with the parameters of config
        Node(package='robot_state_publisher', executable='robot_state_publisher',
             parameters=[{'robot_description': model}], condition=rviz),
        Node(package='rviz2', executable='rviz2', condition=rviz,
             arguments=['-d', os.path.join(share, 'rviz', 'robot.rviz')]),
    ])
