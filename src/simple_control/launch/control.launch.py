"""Start the robot with ros2_control."""
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node
import xacro

SHARE = get_package_share_directory('simple_control')
ROBOT = xacro.process_file(SHARE + '/urdf/robot.xacro').toxml()
CONTROLLERS = SHARE + '/config/controllers.yaml'


def generate_launch_description():
    return LaunchDescription([
        Node(package='robot_state_publisher',
             executable='robot_state_publisher',
             parameters=[{'robot_description': ROBOT}]),
        Node(package='controller_manager',
             executable='ros2_control_node',
             parameters=[CONTROLLERS]),
        Node(package='controller_manager',
             executable='spawner',
             arguments=['joint_state_broadcaster', 'diff_drive_controller']),
    ])
