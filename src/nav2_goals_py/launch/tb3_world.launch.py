# ros2_robotics_course — nav2_goals_py/launch/tb3_world.launch.py
# The TurtleBot3 world in Gazebo, like turtlebot3_world.launch.py, with a gui switch.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 launch nav2_goals_py tb3_world.launch.py              # Gazebo window opens
#   ros2 launch nav2_goals_py tb3_world.launch.py gui:=false   # no window (weak PC, tests)
#
# The robot model comes from TURTLEBOT3_MODEL (burger in this course).
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import AppendEnvironmentVariable, DeclareLaunchArgument
from launch.actions import IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration


def generate_launch_description():
    tb3_gazebo = get_package_share_directory('turtlebot3_gazebo')
    ros_gz_sim = get_package_share_directory('ros_gz_sim')
    world = os.path.join(tb3_gazebo, 'worlds', 'turtlebot3_world.world')

    gui = LaunchConfiguration('gui')

    # A compact Gazebo window: the 3D view and the play controls only.

    gui_config = os.path.join(get_package_share_directory('nav2_goals_py'),

                              'config', 'gazebo_tb3_world.config')
    x_pose = LaunchConfiguration('x_pose')
    y_pose = LaunchConfiguration('y_pose')

    # 1. The simulator: -r runs at once, -s is the server only (no window).
    server = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(ros_gz_sim, 'launch', 'gz_sim.launch.py')),
        launch_arguments={'gz_args': ['-r -s -v2 ', world],
                          'on_exit_shutdown': 'true'}.items())

    # 2. The Gazebo window, only when gui is true.
    client = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(ros_gz_sim, 'launch', 'gz_sim.launch.py')),
        launch_arguments={'gz_args': f'-g -v2 --gui-config {gui_config}',
                          'on_exit_shutdown': 'true'}.items(),
        condition=IfCondition(gui))

    # 3. The robot description on /robot_description and the TF of its links.
    state_publisher = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(tb3_gazebo, 'launch', 'robot_state_publisher.launch.py')),
        launch_arguments={'use_sim_time': 'true'}.items())

    # 4. The robot in the world, and the bridge for /scan, /odom, /cmd_vel, /clock.
    spawn = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(tb3_gazebo, 'launch', 'spawn_turtlebot3.launch.py')),
        launch_arguments={'x_pose': x_pose, 'y_pose': y_pose}.items())

    return LaunchDescription([
        DeclareLaunchArgument('gui', default_value='true',
                              description='Open the Gazebo window'),
        DeclareLaunchArgument('x_pose', default_value='-2.0'),
        DeclareLaunchArgument('y_pose', default_value='-0.5'),
        AppendEnvironmentVariable('GZ_SIM_RESOURCE_PATH',
                                  os.path.join(tb3_gazebo, 'models')),
        server, client, state_publisher, spawn,
    ])
