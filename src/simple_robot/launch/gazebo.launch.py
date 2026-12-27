# ros2_robotics_course: simple_robot/launch/gazebo.launch.py
# Put a URDF file in Gazebo, with /cmd_vel (TwistStamped) and /odom.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 launch simple_robot gazebo.launch.py                        # the finished robot
#   ros2 launch simple_robot gazebo.launch.py model:=my_robot.urdf   # your file, in this folder
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

SHARE = get_package_share_directory('simple_robot')
GZ_SIM = os.path.join(get_package_share_directory('ros_gz_sim'), 'launch', 'gz_sim.launch.py')


def gz_sim(gz_args, **more):
    return IncludeLaunchDescription(PythonLaunchDescriptionSource(GZ_SIM),
                                    launch_arguments={'gz_args': gz_args, **more}.items())


def start(context):
    model = os.path.abspath(LaunchConfiguration('model').perform(context))
    with open(model) as f:
        robot = f.read()
    actions = [
        gz_sim('-r -s -v1 ' + os.path.join(SHARE, 'worlds', 'floor.sdf'), on_exit_shutdown='true'),
        Node(package='robot_state_publisher', executable='robot_state_publisher',
             parameters=[{'use_sim_time': True, 'robot_description': robot}]),
        Node(package='ros_gz_sim', executable='create', output='screen',
             arguments=['-topic', 'robot_description', '-name', 'robot', '-z', '0.051']),
        Node(package='ros_gz_bridge', executable='parameter_bridge',
             arguments=['/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock',
                        '/cmd_vel@geometry_msgs/msg/TwistStamped]gz.msgs.Twist',
                        '/odom@nav_msgs/msg/Odometry[gz.msgs.Odometry',
                        '/tf@tf2_msgs/msg/TFMessage[gz.msgs.Pose_V']),
    ]
    if LaunchConfiguration('gui').perform(context) == 'true':
        actions.append(gz_sim('-g -v1 --gui-config ' + os.path.join(SHARE, 'config', 'gazebo.config')))
    return actions


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument('model', default_value=os.path.join(SHARE, 'urdf', 'simple_robot.urdf'),
                              description='The URDF file'),
        DeclareLaunchArgument('gui', default_value='true', description='Open the Gazebo window'),
        OpaqueFunction(function=start),
    ])
