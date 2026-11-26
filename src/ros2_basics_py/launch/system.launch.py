# ros2_robotics_course — ros2_basics_py/launch/system.launch.py
# Module 10 exercise: one command starts the whole system.
#   ros2 launch ros2_basics_py system.launch.py
#   ros2 launch ros2_basics_py system.launch.py background_r:=200
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
# - turtlesim, node name 'sim', its parameter background_r set from a
#   launch argument (default 150);
# - talker and listener, both remapped from 'topic' to 'chatter';
# - the AddTwoInts server.
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    background_r = LaunchConfiguration('background_r')
    return LaunchDescription([
        DeclareLaunchArgument(
            'background_r', default_value='150',
            description='Red part of the turtlesim background, 0-255'),
        Node(
            package='turtlesim',
            executable='turtlesim_node',
            name='sim',
            parameters=[{'background_r': ParameterValue(background_r, value_type=int)}]
        ),
        Node(
            package='ros2_basics_py',
            executable='talker',
            name='talker',
            remappings=[('topic', 'chatter')],
        ),
        Node(
            package='ros2_basics_py',
            executable='listener',
            name='listener',
            remappings=[('topic', 'chatter')],
            output='screen'
        ),
        Node(
            package='ros2_basics_py',
            executable='add_two_ints_server',
            name='add_two_ints_server',
            output='screen'
        ),
    ])
