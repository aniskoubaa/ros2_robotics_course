"""
Open my_world.sdf in Gazebo, with or without a TurtleBot3.

    ros2 launch simple_world world.launch.py
    ros2 launch simple_world world.launch.py paused:=true
    ros2 launch simple_world world.launch.py robot:=true
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (AppendEnvironmentVariable, DeclareLaunchArgument,
                            IncludeLaunchDescription, OpaqueFunction, SetEnvironmentVariable)
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration


def include(package, name, **arguments):
    path = os.path.join(get_package_share_directory(package), 'launch', name)
    return IncludeLaunchDescription(
        PythonLaunchDescriptionSource(path), launch_arguments=arguments.items())


def start(context):
    def yes(name):
        return LaunchConfiguration(name).perform(context) == 'true'

    config = os.path.join(get_package_share_directory('simple_world'), 'config', 'gazebo.config')
    world = LaunchConfiguration('world').perform(context)
    run = '' if yes('paused') else '-r '
    actions = [include('ros_gz_sim', 'gz_sim.launch.py', on_exit_shutdown='true',
                       gz_args=f'{run}-v1 --gui-config {config} {world}')]
    if yes('robot'):
        actions += [
            include('turtlebot3_gazebo', 'robot_state_publisher.launch.py', use_sim_time='true'),
            include('turtlebot3_gazebo', 'spawn_turtlebot3.launch.py', x_pose='0.0', y_pose='0.0'),
        ]
    return actions


def generate_launch_description():
    world = os.path.join(get_package_share_directory('simple_world'), 'worlds', 'my_world.sdf')
    models = os.path.join(get_package_share_directory('turtlebot3_gazebo'), 'models')
    return LaunchDescription([
        DeclareLaunchArgument('world', default_value=world, description='The world file'),
        DeclareLaunchArgument('paused', default_value='false', description='Start paused'),
        DeclareLaunchArgument('robot', default_value='false', description='Add a TurtleBot3'),
        SetEnvironmentVariable('TURTLEBOT3_MODEL', 'burger'),
        AppendEnvironmentVariable('GZ_SIM_RESOURCE_PATH', models),
        OpaqueFunction(function=start),
    ])
