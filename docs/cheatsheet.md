# Cheat sheet

## Every terminal

```bash
source /opt/ros/jazzy/setup.bash          # ROS 2 (install.sh puts it in ~/.bashrc)
source ~/ros2_ws/install/setup.bash       # our workspace, after each build
```

## Build

```bash
cd ~/ros2_ws
colcon build --symlink-install                        # everything
colcon build --packages-select bug_algorithms_py      # one package
colcon test --packages-select reactive_nav_py && colcon test-result --verbose
```

Python files are linked (`--symlink-install`): edit and run again, no rebuild. C++ files, new
files, `setup.py`, `CMakeLists.txt` and `.msg`/`.srv` files need a rebuild.

## Look at the running system

| Command | Shows |
|---|---|
| `ros2 node list` / `ros2 node info /talker` | nodes, and what one node publishes, subscribes and offers |
| `ros2 topic list -t` | topics with their types |
| `ros2 topic echo /scan --once` | one message |
| `ros2 topic hz /scan` / `ros2 topic info /scan -v` | rate; publishers, subscribers and QoS |
| `ros2 topic pub --once /turtle1/cmd_vel geometry_msgs/msg/Twist "{linear: {x: 1.0}}"` | send one message |
| `ros2 interface show sensor_msgs/msg/LaserScan` | a message definition |
| `ros2 service list -t` / `ros2 service call /add_two_ints course_interfaces/srv/AddTwoInts "{a: 2, b: 3}"` | services |
| `ros2 param list` / `ros2 param get /turtlesim background_r` | parameters |
| `ros2 action list -t` / `ros2 action send_goal ...` | actions |
| `rqt_graph` | the graph of nodes and topics |
| `ros2 run tf2_ros tf2_echo map base_link` / `ros2 run tf2_tools view_frames` | TF2 frames |
| `ros2 bag record --topics /scan /odom` / `ros2 bag play <folder>` / `ros2 bag info <folder>` | record and replay (MCAP files) |

## Robots

| Robot | Velocity topic | Type |
|---|---|---|
| turtlesim | `/turtle1/cmd_vel` | `geometry_msgs/msg/Twist` |
| TurtleBot3 (Jazzy, Gazebo) | `/cmd_vel` | `geometry_msgs/msg/TwistStamped` |
| riotu robot (course 3) | `/cmd_vel` | `geometry_msgs/msg/TwistStamped` |

Stop the TurtleBot3 by hand:

```bash
ros2 topic pub --once /cmd_vel geometry_msgs/msg/TwistStamped "{}"
```

## The course command

`./course help` lists everything: `sim`, `teleop`, `check`, `monitor`, `run`, `build`, `stop`,
`doctor`, `submit`.
