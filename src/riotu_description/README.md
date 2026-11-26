# riotu_description — the riotu differential-drive robot (course 3, modules 2–4)

| File | Module | What |
|---|---|---|
| `urdf/my_robot.urdf` | 2b | a cube and one revolute joint |
| `urdf/wheel_test.urdf` | 2c | a wheel on a continuous joint |
| `urdf/wheel_test_revolute.urdf` | 2c | the MISTAKE kept on purpose: revolute without `<limit>` |
| `urdf/riotu_robot.urdf` | 3 | the robot as plain URDF: chassis, 2 wheels, camera, LiDAR |
| `urdf/riotu_robot.urdf.xacro`, `robot_core.xacro`, `robot.gazebo.xacro` | 4 | Xacro: every number once; Gazebo Harmonic systems |
| `config/bridge.yaml` | 4c | ros_gz_bridge: /clock /cmd_vel /odom /tf /joint_states /riotu/scan /riotu/custom_camera/* |
| `worlds/riotu_world.sdf` | 4c | a floor, a wall ahead, a box on the right, a shelf on the left |
| `launch/display.launch.py` | 2–3 | robot_state_publisher + joint angles (`joints:=gui\|zero\|wave`) + RViz |
| `launch/sim.launch.py` | 4c | Gazebo + spawn + bridge (`gui:=false`, `rviz:=true`, `model:=<abs path>`) |
| `check_model` | 4a | compares the drive-plugin numbers with the URDF wheels, and the bridge with the sensor topics |
| `wave_joints` | 2–3 | moves every joint slowly so RViz shows how it turns |

```bash
check_urdf $(ros2 pkg prefix riotu_description)/share/riotu_description/urdf/riotu_robot.urdf
ros2 launch riotu_description display.launch.py model:=my_robot.urdf joints:=wave
ros2 launch riotu_description display.launch.py model:=riotu_robot.urdf frame:=chassis
ros2 run riotu_description check_model
ros2 launch riotu_description sim.launch.py rviz:=true
ros2 topic pub -r 10 /cmd_vel geometry_msgs/msg/TwistStamped "{twist: {linear: {x: 0.3}}}"
ros2 topic pub --once /cmd_vel geometry_msgs/msg/TwistStamped "{}"     # stop
```

**Fixed (review item 9):** the old Gazebo Classic plugin said `wheel_separation 0.270` and
`wheel_diameter 0.1525`, but the wheels are 0.30 m apart with radius 0.1 m. Here the plugin
reads `${2*wheel_y}` and `${wheel_radius}`, and `check_model` prints `OK: plugins match the URDF`.

**Measured on ROS 2 Jazzy + Gazebo Harmonic (2026-11-03, headless server):**
`check_urdf riotu_robot.urdf` → root `chassis`, 4 children. `/riotu/scan` 29–30 Hz, 720 beams;
camera 320×240. First scan 5 s after `ros2 launch`. 5 s of `linear.x 0.3` → `/odom` x = 1.66 m.
`odom -> chassis` comes from the drive plugin, every other frame from robot_state_publisher.
**Gazebo keeps the last velocity command:** after the publisher stops the robot keeps moving, so
always send one empty `TwistStamped`. `colcon test`: 13 tests (check_urdf on every model, the
revolute-without-limits error, plugin = URDF, wheel_y 0.18 moves both to 0.36, bridge covers
every sensor topic).
