# ros2_robotics_course — ros2_basics_py/launch/param_talker.launch.py
# Start param_talker with its parameters from config/param_talker.yaml,
# and a listener to show the result (lessons 7e and 10a).
#   ros2 launch ros2_basics_py param_talker.launch.py
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    # Installed files are found through the package's share directory.
    params = os.path.join(get_package_share_directory('ros2_basics_py'),
                          'config', 'param_talker.yaml')
    return LaunchDescription([
        Node(package='ros2_basics_py', executable='param_talker',
             name='param_talker', parameters=[params]),
        Node(package='ros2_basics_py', executable='listener',
             name='listener', output='screen'),
    ])
