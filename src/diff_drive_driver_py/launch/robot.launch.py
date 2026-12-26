# ros2_robotics_course — diff_drive_driver_py/launch/robot.launch.py
# The driver of a differential drive robot, on a real or a simulated board.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 launch diff_drive_driver_py robot.launch.py                 # real board
#   ros2 launch diff_drive_driver_py robot.launch.py sim:=true       # simulated board
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess, TimerAction
from launch.conditions import IfCondition, UnlessCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    config = os.path.join(get_package_share_directory('diff_drive_driver_py'),
                          'config', 'robot.yaml')
    sim = LaunchConfiguration('sim')

    def driver(condition, *more):
        return Node(package='diff_drive_driver_py', executable='diff_drive_driver',
                    output='screen', parameters=[config, *more], condition=condition)

    return LaunchDescription([
        DeclareLaunchArgument('sim', default_value='false',
                              description='Use a simulated board'),
        ExecuteProcess(cmd=['ros2', 'run', 'diff_drive_driver_py', 'sim_board',
                            '--motors', '2'],
                       output='screen', condition=IfCondition(sim)),
        # the simulated board needs a moment to create its port
        TimerAction(period=2.0, actions=[
            driver(IfCondition(sim), {'port': '/tmp/motor_board'})]),
        driver(UnlessCondition(sim)),
    ])
