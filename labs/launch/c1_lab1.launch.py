# ros2_robotics_course — labs/launch/c1_lab1.launch.py
# Course 1 lab, part C: one command starts the sensor and the statistics node.
#   ros2 launch labs/launch/c1_lab1.launch.py
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(package='course_labs', executable='c1_lab1_sensor',
             name='lab_sensor', output='screen'),
        # TODO 4: add a Node action for the executable 'c1_lab1_stats' of the
        # package 'course_labs', with name='lab_stats', output='screen' and
        # the parameter limit = 25.0  (parameters=[{'limit': 25.0}]).
    ])
