# ros2_robotics_course — robot_sensors_py/launch/camera_world.launch.py
# Lesson "Color Filtering with HSV":
# A TurtleBot3 Waffle (it has a camera) facing a red and a green ball.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 launch robot_sensors_py camera_world.launch.py            # with the Gazebo window
#   ros2 launch robot_sensors_py camera_world.launch.py gui:=false # simulator only
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (AppendEnvironmentVariable, DeclareLaunchArgument,
                            IncludeLaunchDescription, SetEnvironmentVariable)
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    tb3_gazebo = get_package_share_directory('turtlebot3_gazebo')
    ros_gz_sim = get_package_share_directory('ros_gz_sim')
    models = os.path.join(get_package_share_directory('robot_sensors_py'), 'models')
    world = os.path.join(tb3_gazebo, 'worlds', 'empty_world.world')
    gui = LaunchConfiguration('gui')
    # A compact Gazebo window: the 3D view and the play controls only.
    gui_config = os.path.join(get_package_share_directory('robot_sensors_py'),
                              'config', 'gazebo_camera_world.config')

    def ball(color, x, y):
        return Node(package='ros_gz_sim', executable='create', output='screen',
                    arguments=['-name', f'{color}_ball',
                               '-file', os.path.join(models, f'{color}_ball.sdf'),
                               '-x', str(x), '-y', str(y), '-z', '0.15'])

    return LaunchDescription([
        DeclareLaunchArgument('gui', default_value='true',
                              description='Open the Gazebo window'),
        # The Waffle is the TurtleBot3 model with a camera.
        SetEnvironmentVariable('TURTLEBOT3_MODEL', 'waffle'),
        AppendEnvironmentVariable('GZ_SIM_RESOURCE_PATH', os.path.join(tb3_gazebo, 'models')),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(ros_gz_sim, 'launch', 'gz_sim.launch.py')),
            launch_arguments={'gz_args': ['-r -s -v2 ', world],
                              'on_exit_shutdown': 'true'}.items()),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(ros_gz_sim, 'launch', 'gz_sim.launch.py')),
            launch_arguments={'gz_args': f'-g -v2 --gui-config {gui_config}'}.items(),
            condition=IfCondition(gui)),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(tb3_gazebo, 'launch', 'robot_state_publisher.launch.py')),
            launch_arguments={'use_sim_time': 'true'}.items()),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(tb3_gazebo, 'launch', 'spawn_turtlebot3.launch.py'))),
        # two balls 1.5 m in front of the robot: red on its left, green on its right
        ball('red', 1.5, 0.4),
        ball('green', 1.5, -0.4),
    ])
