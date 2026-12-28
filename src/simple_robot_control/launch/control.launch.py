# ros2_robotics_course: simple_robot_control/launch/control.launch.py
# Drive the simple robot with ros2_control.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 launch simple_robot_control control.launch.py                     # mock hardware, in RViz
#   ros2 launch simple_robot_control control.launch.py hardware:=gazebo    # the simulated robot
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
import xacro

SHARE = get_package_share_directory('simple_robot_control')
ROBOT = os.path.join(SHARE, 'urdf', 'simple_robot.urdf.xacro')
CONTROLLERS = os.path.join(SHARE, 'config', 'controllers.yaml')


def gz_sim(gz_args, **more):
    path = os.path.join(get_package_share_directory('ros_gz_sim'), 'launch', 'gz_sim.launch.py')
    return IncludeLaunchDescription(PythonLaunchDescriptionSource(path),
                                    launch_arguments={'gz_args': gz_args, **more}.items())


def mock():
    """No robot: this node is the controller manager."""
    return [Node(package='controller_manager', executable='ros2_control_node',
                 parameters=[CONTROLLERS], output='screen')]


def gazebo(gui):
    """Simulated robot: Gazebo starts the controller manager (see the plugin in the URDF)."""
    robot = get_package_share_directory('simple_robot')
    actions = [
        gz_sim('-r -s -v1 ' + os.path.join(robot, 'worlds', 'floor.sdf'), on_exit_shutdown='true'),
        Node(package='ros_gz_sim', executable='create', output='screen',
             arguments=['-topic', 'robot_description', '-name', 'robot', '-z', '0.051']),
        Node(package='ros_gz_bridge', executable='parameter_bridge',
             arguments=['/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock']),
    ]
    if gui:
        actions.append(gz_sim('-g -v1 --gui-config ' + os.path.join(robot, 'config', 'gazebo.config')))
    return actions


def start(context):
    hardware = LaunchConfiguration('hardware').perform(context)
    gui = LaunchConfiguration('gui').perform(context) == 'true'
    sim = hardware == 'gazebo'
    robot = xacro.process_file(ROBOT, mappings={'hardware': hardware}).toxml()
    nodes = gazebo(gui) if sim else mock()
    nodes += [
        Node(package='robot_state_publisher', executable='robot_state_publisher',
             parameters=[{'use_sim_time': sim, 'robot_description': robot}]),
        Node(package='controller_manager', executable='spawner', output='screen',
             arguments=['joint_state_broadcaster', 'diff_drive_controller']),
    ]
    if gui and not sim:
        nodes.append(Node(package='rviz2', executable='rviz2',
                          arguments=['-d', os.path.join(SHARE, 'config', 'view.rviz')]))
    return nodes


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument('hardware', default_value='mock', choices=['mock', 'gazebo'],
                              description='Which hardware is behind the controllers'),
        DeclareLaunchArgument('gui', default_value='true', description='Open RViz or Gazebo'),
        OpaqueFunction(function=start),
    ])
