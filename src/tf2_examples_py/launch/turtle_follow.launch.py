# ros2_robotics_course — tf2_examples_py/launch/turtle_follow.launch.py
# turtlesim + one frame per turtle + a follower: the TF2 turtle demo (lesson 1b).
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
"""
Start the TF2 turtle demo.

    ros2 launch tf2_examples_py turtle_follow.launch.py
    ros2 run turtlesim turtle_teleop_key                 # drive turtle1, turtle2 follows

Four nodes: turtlesim, a broadcaster for each turtle (world -> turtle1,
world -> turtle2), and the follower that listens to TF2 and drives turtle2.
"""

from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(package='turtlesim', executable='turtlesim_node', name='sim'),
        Node(package='tf2_examples_py', executable='turtle_broadcaster',
             name='broadcaster1', parameters=[{'turtle': 'turtle1'}]),
        Node(package='tf2_examples_py', executable='turtle_broadcaster',
             name='broadcaster2', parameters=[{'turtle': 'turtle2'}]),
        Node(package='tf2_examples_py', executable='turtle_follower',
             name='follower', parameters=[{'target': 'turtle1'}]),
    ])
