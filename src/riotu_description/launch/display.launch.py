# ros2_robotics_course — riotu_description/launch/display.launch.py
# Show a robot model in RViz: robot_state_publisher + joint states + RViz (modules 2-3).
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
"""
Show a robot model in RViz.

    ros2 launch riotu_description display.launch.py                         # riotu, Xacro
    ros2 launch riotu_description display.launch.py model:=riotu_robot.urdf frame:=chassis
    ros2 launch riotu_description display.launch.py model:=my_robot.urdf    # lesson 2b
    ros2 launch riotu_description display.launch.py joints:=wave            # joints move alone

Three nodes:
  1. robot_state_publisher reads the model, publishes it on /robot_description,
     the fixed joints on /tf_static and the moving joints on /tf.
  2. One source of joint angles on /joint_states:
       joints:=gui    sliders (joint_state_publisher_gui), the default
       joints:=zero   all angles 0 (joint_state_publisher)
       joints:=wave   every joint moves slowly (wave_joints)
  3. RViz with the robot model and its frames. frame:= is the RViz fixed frame: use
     the root link of the model (base_link, or chassis for riotu_robot.urdf).
"""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import (Command, EqualsSubstitution, LaunchConfiguration,
                                  PathJoinSubstitution)
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    share = FindPackageShare('riotu_description')
    # xacro also reads a plain .urdf file, so one command serves every model.
    # An absolute path in model:= replaces the urdf/ folder.
    model_file = PathJoinSubstitution([share, 'urdf', LaunchConfiguration('model')])
    description = ParameterValue(Command(['xacro ', model_file]), value_type=str)
    rviz_config = PathJoinSubstitution([share, 'rviz', 'display.rviz'])
    joints = LaunchConfiguration('joints')

    return LaunchDescription([
        DeclareLaunchArgument('model', default_value='riotu_robot.urdf.xacro',
                              description='A file in urdf/, or an absolute path'),
        DeclareLaunchArgument('joints', default_value='gui',
                              description='gui, zero or wave'),
        DeclareLaunchArgument('frame', default_value='base_link',
                              description='RViz fixed frame (a link of the model)'),
        DeclareLaunchArgument('rviz', default_value='true', description='Start RViz'),

        Node(package='robot_state_publisher', executable='robot_state_publisher',
             parameters=[{'robot_description': description}]),

        Node(package='joint_state_publisher_gui', executable='joint_state_publisher_gui',
             condition=IfCondition(EqualsSubstitution(joints, 'gui'))),
        Node(package='joint_state_publisher', executable='joint_state_publisher',
             condition=IfCondition(EqualsSubstitution(joints, 'zero'))),
        Node(package='riotu_description', executable='wave_joints',
             condition=IfCondition(EqualsSubstitution(joints, 'wave'))),

        Node(package='rviz2', executable='rviz2',
             arguments=['-d', rviz_config, '-f', LaunchConfiguration('frame')],
             condition=IfCondition(LaunchConfiguration('rviz'))),
    ])
