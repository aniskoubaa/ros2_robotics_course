# ros2_robotics_course — riotu_description/launch/sim.launch.py
# Gazebo Harmonic + the riotu robot + the ROS 2 bridge (lesson 4c).
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
"""
Start Gazebo, spawn the riotu robot and bridge its topics to ROS 2.

    ros2 launch riotu_description sim.launch.py                 # world + robot + bridge
    ros2 launch riotu_description sim.launch.py rviz:=true      # also RViz
    ros2 launch riotu_description sim.launch.py gui:=false      # no Gazebo window
    ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -p stamped:=true

What starts:
  1. gz sim with worlds/riotu_world.sdf (the server, and the window unless gui:=false)
  2. robot_state_publisher with the Xacro model
  3. ros_gz_sim create: reads /robot_description and builds the robot in Gazebo
  4. ros_gz_bridge with config/bridge.yaml: /clock /cmd_vel /odom /tf /joint_states
     /riotu/scan /riotu/custom_camera/image_raw and camera_info
"""

from launch import LaunchDescription
from launch.actions import (AppendEnvironmentVariable, DeclareLaunchArgument,
                            IncludeLaunchDescription)
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    share = FindPackageShare('riotu_description')
    gz_sim = PathJoinSubstitution([FindPackageShare('ros_gz_sim'), 'launch', 'gz_sim.launch.py'])
    world = LaunchConfiguration('world')
    # An absolute path in model:= or bridge:= replaces the package folder.
    model_file = PathJoinSubstitution([share, 'urdf', LaunchConfiguration('model')])
    description = ParameterValue(Command(['xacro ', model_file]), value_type=str)
    bridge_file = PathJoinSubstitution([share, 'config', LaunchConfiguration('bridge')])

    return LaunchDescription([
        DeclareLaunchArgument('world', description='SDF world file',
                              default_value=PathJoinSubstitution(
                                  [share, 'worlds', 'riotu_world.sdf'])),
        DeclareLaunchArgument('model', default_value='riotu_robot.urdf.xacro',
                              description='A file in urdf/, or an absolute path'),
        DeclareLaunchArgument('bridge', default_value='bridge.yaml',
                              description='A file in config/, or an absolute path'),
        DeclareLaunchArgument('gui', default_value='true', description='Show Gazebo'),
        DeclareLaunchArgument('rviz', default_value='false', description='Also start RViz'),
        DeclareLaunchArgument('x', default_value='0.0'),
        DeclareLaunchArgument('y', default_value='0.0'),

        # Gazebo finds package://riotu_description/meshes/... through this path.
        AppendEnvironmentVariable('GZ_SIM_RESOURCE_PATH', PathJoinSubstitution([share, '..'])),

        # 1. Gazebo: the server runs the physics, the window only shows it.
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(gz_sim),
            launch_arguments={'gz_args': ['-r -s -v1 ', world],
                              'on_exit_shutdown': 'true'}.items()),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(gz_sim),
            launch_arguments={'gz_args': ['-g -v1 --gui-config ',
                                          PathJoinSubstitution([share, 'config', 'gazebo_riotu_world.config'])]}.items(),
            condition=IfCondition(LaunchConfiguration('gui'))),

        # 2. The robot description, with simulated time.
        Node(package='robot_state_publisher', executable='robot_state_publisher',
             parameters=[{'robot_description': description, 'use_sim_time': True}]),

        # 3. Build the robot in Gazebo from /robot_description.
        Node(package='ros_gz_sim', executable='create',
             arguments=['-name', 'riotu', '-topic', 'robot_description',
                        '-x', LaunchConfiguration('x'), '-y', LaunchConfiguration('y'),
                        '-z', '0.02']),

        # 4. Copy the Gazebo topics to ROS 2 (and /cmd_vel the other way).
        Node(package='ros_gz_bridge', executable='parameter_bridge',
             parameters=[{'config_file': bridge_file, 'use_sim_time': True}]),

        Node(package='rviz2', executable='rviz2',
             arguments=['-d', PathJoinSubstitution([share, 'rviz', 'sim.rviz'])],
             parameters=[{'use_sim_time': True}],
             condition=IfCondition(LaunchConfiguration('rviz'))),
    ])
