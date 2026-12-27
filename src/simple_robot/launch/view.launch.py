# ros2_robotics_course: simple_robot/launch/view.launch.py
# Show a URDF file in RViz.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 launch simple_robot view.launch.py                        # the finished robot
#   ros2 launch simple_robot view.launch.py model:=my_robot.urdf   # your file, in this folder
#   ros2 launch simple_robot view.launch.py joints:=gui            # sliders turn the wheels
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

SHARE = get_package_share_directory('simple_robot')


def start(context):
    model = os.path.abspath(LaunchConfiguration('model').perform(context))
    gui = LaunchConfiguration('joints').perform(context) == 'gui'
    joints = 'joint_state_publisher_gui' if gui else 'joint_state_publisher'
    with open(model) as f:
        robot = f.read()
    nodes = [
        Node(package='robot_state_publisher', executable='robot_state_publisher',
             parameters=[{'robot_description': robot}]),
        Node(package=joints, executable=joints),
    ]
    if LaunchConfiguration('rviz').perform(context) == 'true':
        nodes.append(Node(package='rviz2', executable='rviz2',
                          arguments=['-d', os.path.join(SHARE, 'config', 'view.rviz')]))
    return nodes


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument('model', default_value=os.path.join(SHARE, 'urdf', 'simple_robot.urdf'),
                              description='The URDF file'),
        DeclareLaunchArgument('joints', default_value='zero', description='zero or gui'),
        DeclareLaunchArgument('rviz', default_value='true', description='Start RViz'),
        OpaqueFunction(function=start),
    ])
