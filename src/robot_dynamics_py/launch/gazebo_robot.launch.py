# ros2_robotics_course — robot_dynamics_py/launch/gazebo_robot.launch.py
# The example robot of the unit Robot Dynamics in Gazebo, with /cmd_vel and /odom.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 launch robot_dynamics_py gazebo_robot.launch.py
#   ros2 launch robot_dynamics_py gazebo_robot.launch.py mass:=40.0 gui:=false
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    share = get_package_share_directory('robot_dynamics_py')
    gz_sim = PythonLaunchDescriptionSource(
        os.path.join(get_package_share_directory('ros_gz_sim'), 'launch', 'gz_sim.launch.py'))
    robot = Command([
        'xacro ', os.path.join(share, 'urdf', 'dynamics_robot.urdf.xacro'),
        ' mass:=', LaunchConfiguration('mass'),
        ' inertia:=', LaunchConfiguration('inertia'),
        ' effort:=', LaunchConfiguration('effort')])
    return LaunchDescription([
        DeclareLaunchArgument('mass', default_value='20.0', description='kg'),
        DeclareLaunchArgument('inertia', default_value='1.2', description='kg m^2'),
        DeclareLaunchArgument('effort', default_value='0.25', description='N m, each wheel'),
        DeclareLaunchArgument('gui', default_value='true', description='Open the Gazebo window'),
        IncludeLaunchDescription(gz_sim, launch_arguments={
            'gz_args': '-r -s -v2 ' + os.path.join(share, 'worlds', 'flat_floor.sdf'),
            'on_exit_shutdown': 'true'}.items()),
        IncludeLaunchDescription(gz_sim, launch_arguments={'gz_args': '-g -v2'}.items(),
                                 condition=IfCondition(LaunchConfiguration('gui'))),
        Node(package='robot_state_publisher', executable='robot_state_publisher',
             parameters=[{'use_sim_time': True,
                          'robot_description': ParameterValue(robot, value_type=str)}]),
        Node(package='ros_gz_sim', executable='create', output='screen',
             arguments=['-topic', 'robot_description', '-name', 'robot', '-z', '0.051']),
        Node(package='ros_gz_bridge', executable='parameter_bridge', output='screen',
             arguments=['/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock',
                        '/cmd_vel@geometry_msgs/msg/TwistStamped]gz.msgs.Twist',
                        '/odom@nav_msgs/msg/Odometry[gz.msgs.Odometry',
                        '/tf@tf2_msgs/msg/TFMessage[gz.msgs.Pose_V']),
    ])
