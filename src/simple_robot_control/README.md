# simple_robot_control: drive the simple robot with ros2_control

The robot of the package `simple_robot`, but `ros2_control` moves the wheels. The same controllers and the same
settings work with mock hardware (no robot at all) and with the simulated robot in Gazebo.

| File | What it says |
|---|---|
| `urdf/simple_robot.urdf.xacro` | the robot, and the tag `<ros2_control>`: which hardware, and which joints |
| `config/controllers.yaml` | which controllers, the names of the wheels, and the sizes |
| `launch/control.launch.py` | starts everything: the robot, the controller manager, and the controllers |

## Prepare

```bash
sudo apt install ros-jazzy-ros2-control ros-jazzy-ros2-controllers ros-jazzy-gz-ros2-control
cd ~/ros2_ws
colcon build --packages-select simple_robot simple_robot_control && source install/setup.bash
```

## Start

```bash
ros2 launch simple_robot_control control.launch.py                     # mock hardware, in RViz
ros2 launch simple_robot_control control.launch.py hardware:=gazebo    # the simulated robot
```

In a second terminal, look at the controllers. Both must be `active`:

```bash
ros2 control list_controllers
ros2 control list_hardware_interfaces
```

Drive forward with 0.2 m/s (Ctrl-C to stop the command; the robot stops after 0.5 s):

```bash
ros2 topic pub -r 10 /diff_drive_controller/cmd_vel geometry_msgs/msg/TwistStamped "{twist: {linear: {x: 0.2}}}"
ros2 topic echo /joint_states --field velocity
```

| Command | Left wheel | Right wheel |
|---|---|---|
| 0.2 m/s | 4.0 rad/s | 4.0 rad/s |
| 0.5 rad/s | -1.8 rad/s | 1.8 rad/s |
| both | 2.2 rad/s | 5.8 rad/s |

## Your turn

1. In `controllers.yaml`, write `left_wheel_joint` for the left wheel. Build and start again. What does
   `ros2 control list_controllers` show, and what is the message of the controller manager?
2. Write 0.10 for `wheel_radius`, and drive with 0.2 m/s in Gazebo. How fast do the wheels turn, and why is `/diff_drive_controller/odom` wrong?
3. Stop the controller with `ros2 control set_controller_state diff_drive_controller inactive`. Can you still drive?

Tested on ROS 2 Jazzy with ros2_control 4.45.2, ros2_controllers 4.40.1 and gz_ros2_control 1.2.19.
