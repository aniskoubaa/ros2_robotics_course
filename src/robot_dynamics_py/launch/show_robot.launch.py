# ros2_robotics_course — robot_dynamics_py/launch/show_robot.launch.py
# Show the example robot of the unit Robot Dynamics in RViz, with its links and frames.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 launch robot_dynamics_py show_robot.launch.py              # sliders turn the wheels
#   ros2 launch robot_dynamics_py show_robot.launch.py joints:=wave # the wheels turn alone
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration


def generate_launch_description():
    model = os.path.join(get_package_share_directory('robot_dynamics_py'),
                         'urdf', 'dynamics_robot.urdf.xacro')
    display = os.path.join(get_package_share_directory('riotu_description'),
                           'launch', 'display.launch.py')
    return LaunchDescription([
        DeclareLaunchArgument('joints', default_value='gui', description='gui, zero or wave'),
        DeclareLaunchArgument('rviz', default_value='true', description='Start RViz'),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(display),
            launch_arguments={'model': model, 'joints': LaunchConfiguration('joints'),
                              'rviz': LaunchConfiguration('rviz')}.items()),
    ])
