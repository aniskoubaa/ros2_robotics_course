# simple_control

The code of the live coding video "Set Up ros2_control from an Empty File" (course 2, unit ros2_control).
Three small files, and a robot with two wheels drives. No real robot and no simulator: the hardware is a mock.

| File | What it says |
|---|---|
| `urdf/robot.xacro` | the tag `<ros2_control>`: which hardware, which joints, which interfaces |
| `launch/control.launch.py` | starts the robot description, the controller manager, and the controllers |
| `config/controllers.yaml` | which controllers, the names of the wheels, and the sizes |

`urdf/body.xacro` is the robot itself, from the package `simple_robot`.

```bash
sudo apt install ros-jazzy-ros2-control ros-jazzy-ros2-controllers
ros2 launch simple_control control.launch.py                                          # terminal 1
rviz2 -d $(ros2 pkg prefix simple_control)/share/simple_control/config/view.rviz      # terminal 2
ros2 control list_hardware_interfaces                                                 # terminal 3
ros2 control list_controllers
ros2 topic pub -r 10 /diff_drive_controller/cmd_vel geometry_msgs/msg/TwistStamped "{twist: {linear: {x: 0.2}}}"
```

The same robot in Gazebo: package `simple_robot_control`.

Try it: write a wrong name for the left wheel in `controllers.yaml`. What does `ros2 control list_controllers` show?
