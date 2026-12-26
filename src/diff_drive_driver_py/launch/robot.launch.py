# ros2_robotics_course — diff_drive_driver_py/launch/robot.launch.py
# The driver of a differential drive robot, on a real or a simulated board.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 launch diff_drive_driver_py robot.launch.py                 # real board
#   ros2 launch diff_drive_driver_py robot.launch.py sim:=true       # simulated board
#   ros2 launch diff_drive_driver_py robot.launch.py sim:=true rviz:=true   # and see the robot
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess, TimerAction
from launch.conditions import IfCondition, UnlessCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    share = get_package_share_directory('diff_drive_driver_py')
    config = os.path.join(share, 'config', 'robot.yaml')
    with open(os.path.join(share, 'urdf', 'robot.urdf')) as f:
        model = f.read()
    sim = LaunchConfiguration('sim')
    rviz = IfCondition(LaunchConfiguration('rviz'))

    def driver(condition, *more):
        return Node(package='diff_drive_driver_py', executable='diff_drive_driver',
                    output='screen', parameters=[config, *more], condition=condition)

    return LaunchDescription([
        DeclareLaunchArgument('sim', default_value='false',
                              description='Use a simulated board'),
        DeclareLaunchArgument('rviz', default_value='false',
                              description='Show the robot and its path in RViz'),
        ExecuteProcess(cmd=['ros2', 'run', 'diff_drive_driver_py', 'sim_board',
                            '--motors', '2'],
                       output='screen', condition=IfCondition(sim)),
        # the simulated board needs a moment to create its port
        TimerAction(period=2.0, actions=[
            driver(IfCondition(sim), {'port': '/tmp/motor_board'})]),
        driver(UnlessCondition(sim)),
        Node(package='robot_state_publisher', executable='robot_state_publisher',
             parameters=[{'robot_description': model}], condition=rviz),
        Node(package='rviz2', executable='rviz2', condition=rviz,
             arguments=['-d', os.path.join(share, 'rviz', 'robot.rviz')]),
    ])
