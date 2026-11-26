# ros2_robotics_course — nav2_goals_py/launch/navigation.launch.py
# Nav2 on the simulated TurtleBot3 with a saved map (lessons 5b and 6a-6d).
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
# The same nodes as the lesson command
#   ros2 launch turtlebot3_navigation2 navigation2.launch.py use_sim_time:=True map:=$HOME/map.yaml
# with three switches:
#   map:=<file.yaml>   the map to load      (default: the TurtleBot3 world map of this package)
#   rviz:=false        no RViz window
#   bt:=<file.xml>     the behavior tree of NavigateToPose (default: the Nav2 default tree)
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from nav2_common.launch import RewrittenYaml


def nav2_with_options(context):
    nav2_bringup = get_package_share_directory('nav2_bringup')
    model = os.environ.get('TURTLEBOT3_MODEL', 'burger')
    params = LaunchConfiguration('params_file').perform(context) or os.path.join(
        get_package_share_directory('turtlebot3_navigation2'), 'param', model + '.yaml')

    # A custom behavior tree is one parameter of bt_navigator: rewrite it in the params file.
    bt = LaunchConfiguration('bt').perform(context)
    if bt:
        params = RewrittenYaml(source_file=params, root_key='',
                               param_rewrites={'default_nav_to_pose_bt_xml': bt},
                               convert_types=True)

    return [IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(nav2_bringup, 'launch', 'bringup_launch.py')),
        launch_arguments={'map': LaunchConfiguration('map'),
                          'use_sim_time': 'True',
                          'params_file': params}.items())]


def generate_launch_description():
    here = get_package_share_directory('nav2_goals_py')
    # The TurtleBot3 navigation layout with no side panels (rviz/navigation.rviz).
    rviz_config = os.path.join(here, 'rviz', 'navigation.rviz')

    return LaunchDescription([
        DeclareLaunchArgument('map', default_value=os.path.join(here, 'maps', 'tb3_world.yaml')),
        DeclareLaunchArgument('params_file', default_value=''),
        DeclareLaunchArgument('bt', default_value=''),
        DeclareLaunchArgument('rviz', default_value='true'),
        OpaqueFunction(function=nav2_with_options),
        Node(package='rviz2', executable='rviz2', name='rviz2',
             arguments=['-d', rviz_config],
             parameters=[{'use_sim_time': True}],
             condition=IfCondition(LaunchConfiguration('rviz'))),
    ])
