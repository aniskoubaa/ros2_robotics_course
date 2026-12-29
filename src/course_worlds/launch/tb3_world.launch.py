# ros2_robotics_course — course_worlds/launch/tb3_world.launch.py
# Start a TurtleBot3 Burger in one of the course worlds (Gazebo Harmonic).
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.

"""Start a TurtleBot3 Burger in one of the course worlds (Gazebo Harmonic).

    ros2 launch course_worlds tb3_world.launch.py world:=bug_arena
    ros2 launch course_worlds tb3_world.launch.py world:=avoid_arena gui:=false
    ros2 launch course_worlds tb3_world.launch.py world:=bug_arena rviz:=true

Shorter:  ros2 launch course_worlds bug_world.launch.py
          ros2 launch course_worlds avoid_world.launch.py

What this file starts, in order:
  1. Gazebo with the world (worlds/<world>.sdf): the server always, the
     window only when gui:=true
  2. The Burger, at the world origin facing +x (so odom = world)
  3. robot_state_publisher: base_link -> base_scan and the wheels
  4. The bridge: /scan, /odom, /tf, /clock, /imu, /joint_states and /cmd_vel
     (TwistStamped on Jazzy), plus /ground_truth, where Gazebo says the
     robot REALLY is (only the lab monitors use it; a real robot has none)
  5. RViz, when rviz:=true
"""

import os
import tempfile

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (AppendEnvironmentVariable, DeclareLaunchArgument,
                            IncludeLaunchDescription, OpaqueFunction,
                            SetEnvironmentVariable)
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

# Two changes to a COPY of the official Burger model (the original is not
# touched), as in the EE 414 house lab:
# 1. /ground_truth: Gazebo publishes where the robot really is, so a monitor
#    can measure a run without trusting /odom.
# 2. Gentler acceleration: with the official limits every start and stop
#    makes the tall Burger rock and slip, and /odom drifts by a few degrees
#    at each turn. 0.2 m/s^2 and 0.5 rad/s^2 keep /odom within about 2 cm.
GROUND_TRUTH_PLUGIN = """
    <plugin filename="gz-sim-odometry-publisher-system"
            name="gz::sim::systems::OdometryPublisher">
      <odom_frame>world</odom_frame>
      <robot_base_frame>base_footprint</robot_base_frame>
      <odom_topic>ground_truth</odom_topic>
      <tf_topic>ground_truth_tf</tf_topic>
      <odom_publish_frequency>20</odom_publish_frequency>
      <dimensions>2</dimensions>
    </plugin>
  </model>"""
ACCEL_OLD = '<max_linear_acceleration>1.0</max_linear_acceleration>'
ACCEL_NEW = """<max_linear_acceleration>0.2</max_linear_acceleration>
      <min_linear_acceleration>-0.2</min_linear_acceleration>
      <max_angular_acceleration>0.5</max_angular_acceleration>
      <min_angular_acceleration>-0.5</min_angular_acceleration>"""


def course_robot_sdf(sdf_path):
    """Write a copy of the official Burger model with the two changes above."""
    with open(sdf_path) as f:
        text = f.read()
    if ACCEL_OLD not in text:
        raise RuntimeError(f'{sdf_path}: acceleration line not found; the TurtleBot3 model changed')
    text = text.replace(ACCEL_OLD, ACCEL_NEW)
    head, _, tail = text.rpartition('</model>')
    out = os.path.join(tempfile.gettempdir(), f'course_burger_{os.getuid()}.sdf')
    with open(out, 'w') as f:
        f.write(head + GROUND_TRUTH_PLUGIN + tail)
    return out


def launch_setup(context):
    here = get_package_share_directory('course_worlds')
    tb3 = get_package_share_directory('turtlebot3_gazebo')
    ros_gz_sim = get_package_share_directory('ros_gz_sim')

    world_name = LaunchConfiguration('world').perform(context)
    world = os.path.join(here, 'worlds', f'{world_name}.sdf')
    gui_config = os.path.join(here, 'config', f'gazebo_{world_name}.config')
    rviz_config = os.path.join(here, 'rviz', f'{world_name}.rviz')
    bridge_yaml = os.path.join(tb3, 'params', 'turtlebot3_burger_bridge.yaml')
    robot_sdf = course_robot_sdf(
        os.path.join(tb3, 'models', 'turtlebot3_burger', 'model.sdf'))
    with open(os.path.join(tb3, 'urdf', 'turtlebot3_burger.urdf')) as f:
        robot_urdf = f.read()

    return [
        # 1. Gazebo: the server always, the window only when gui:=true.
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(ros_gz_sim, 'launch', 'gz_sim.launch.py')),
            launch_arguments={'gz_args': f'-r -s -v1 {world}',
                              'on_exit_shutdown': 'true'}.items()),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(ros_gz_sim, 'launch', 'gz_sim.launch.py')),
            launch_arguments={'gz_args': f'-g -v1 --gui-config {gui_config}',
                              'on_exit_shutdown': 'true'}.items(),
            condition=IfCondition(LaunchConfiguration('gui'))),

        # 2. The robot.
        Node(package='ros_gz_sim', executable='create', output='screen',
             arguments=['-name', 'burger', '-file', robot_sdf,
                        '-x', LaunchConfiguration('x'), '-y', LaunchConfiguration('y'),
                        '-z', '0.01', '-Y', LaunchConfiguration('yaw')]),

        # 3. The robot's fixed frames.
        Node(package='robot_state_publisher', executable='robot_state_publisher',
             output='screen',
             parameters=[{'use_sim_time': True, 'robot_description': robot_urdf}]),

        # 4. Gazebo <-> ROS 2 topics.
        Node(package='ros_gz_bridge', executable='parameter_bridge', output='screen',
             arguments=['--ros-args', '-p', f'config_file:={bridge_yaml}']),
        Node(package='ros_gz_bridge', executable='parameter_bridge', output='screen',
             name='ground_truth_bridge',
             arguments=['/ground_truth@nav_msgs/msg/Odometry[gz.msgs.Odometry']),

        # 5. RViz.
        Node(package='rviz2', executable='rviz2', arguments=['-d', rviz_config],
             parameters=[{'use_sim_time': True}], output='log',
             condition=IfCondition(LaunchConfiguration('rviz'))),
    ]


def generate_launch_description():
    tb3 = get_package_share_directory('turtlebot3_gazebo')
    return LaunchDescription([
        DeclareLaunchArgument('world', default_value='bug_arena',
                              description='avoid_arena, box_arena, bug_arena, '
                                          'spiral_arena or comb_arena'),
        DeclareLaunchArgument('gui', default_value='true',
                              description='Show the Gazebo window.'),
        DeclareLaunchArgument('rviz', default_value='false',
                              description='Also open RViz.'),
        DeclareLaunchArgument('x', default_value='0.0'),
        DeclareLaunchArgument('y', default_value='0.0'),
        DeclareLaunchArgument('yaw', default_value='0.0'),
        SetEnvironmentVariable('TURTLEBOT3_MODEL', 'burger'),
        AppendEnvironmentVariable('GZ_SIM_RESOURCE_PATH', os.path.join(tb3, 'models')),
        OpaqueFunction(function=launch_setup),
    ])
