# ros2_robotics_course — ros2_basics_py/launch/talker_listener.launch.py
# Lesson 10a, Python format: start the talker and the listener together.
#   ros2 launch ros2_basics_py talker_listener.launch.py
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(package='ros2_basics_py',
             executable='talker', name='talker'),
        Node(package='ros2_basics_py',
             executable='listener', name='listener',
             output='screen'),
    ])
