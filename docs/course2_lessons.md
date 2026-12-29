# Course 2: every lesson, and its code

**ROS 2 Motion, Perception and Control**, the second course of the program *Robotics with ROS 2* by
Prof. Anis Koubaa. The lessons are in the order of the course. A lesson without a link has no program.

Build once, and then run any program:

```bash
cd ~/ros2_ws && colcon build --symlink-install && source install/setup.bash
```

## Welcome and Course Map

| Lesson | Code |
|---|---|
| Welcome and Course Map | – |

## Moving the Turtle

| Lesson | Code |
|---|---|
| Turtlesim Motion in Python | [`turtle_motion_py/turtle_motion_py/mover.py`](../src/turtle_motion_py/turtle_motion_py/mover.py) |
| Stopping Conditions | [`turtle_motion_py/turtle_motion_py/mover_timed.py`](../src/turtle_motion_py/turtle_motion_py/mover_timed.py) |
| Turtlesim Motion in C++ | [`turtle_motion_cpp/src/mover_timed.cpp`](../src/turtle_motion_cpp/src/mover_timed.cpp) |
| RoboCleaner: Motion Types and Topics | [`turtle_motion_py/turtle_motion_py/robot_cleaner.py`](../src/turtle_motion_py/turtle_motion_py/robot_cleaner.py) |
| Robot Pose and Distance | [`turtle_motion_py/turtle_motion_py/robot_pose.py`](../src/turtle_motion_py/turtle_motion_py/robot_pose.py) |
| Move and Rotate | [`turtle_motion_py/turtle_motion_py/robot_cleaner.py`](../src/turtle_motion_py/turtle_motion_py/robot_cleaner.py) |
| Live Coding: Write a Turtle Mover | [`simple_turtle`](../src/simple_turtle) |
| Go to Goal | [`turtle_motion_py/turtle_motion_py/robot_cleaner.py`](../src/turtle_motion_py/turtle_motion_py/robot_cleaner.py) |
| P-Control and Feedback | [`turtle_motion_py/turtle_motion_py/robot_cleaner.py`](../src/turtle_motion_py/turtle_motion_py/robot_cleaner.py) |
| Spiral and Grid Motion | [`turtle_motion_py/turtle_motion_py/robot_cleaner.py`](../src/turtle_motion_py/turtle_motion_py/robot_cleaner.py) |
| Live Coding: Clean the Floor in Lanes | [`simple_turtle`](../src/simple_turtle) |
| Lab: Drive the Turtle to a Goal | [`labs/c2_lab1_turtle_go_to_goal.md`](../labs/c2_lab1_turtle_go_to_goal.md) |

## Sensors and State Estimation

| Lesson | Code |
|---|---|
| Encoders and Odometry | – |
| Differential Drive Kinematics | [`robot_sensors_py/robot_sensors_py/diff_drive.py`](../src/robot_sensors_py/robot_sensors_py/diff_drive.py) |
| The Inertial Measurement Unit | [`robot_sensors_py/robot_sensors_py/imu_reader.py`](../src/robot_sensors_py/robot_sensors_py/imu_reader.py) |
| Live Coding: Turn the Robot with the IMU | [`simple_gyro`](../src/simple_gyro) |
| GPS and Odometry | [`robot_sensors_py/robot_sensors_py/odom_reader.py`](../src/robot_sensors_py/robot_sensors_py/odom_reader.py) |
| The Kalman Filter | [`robot_sensors_py/robot_sensors_py/kalman_1d.py`](../src/robot_sensors_py/robot_sensors_py/kalman_1d.py) |
| The Kalman Filter in Practice | [`robot_sensors_py/config/ekf.yaml`](../src/robot_sensors_py/config/ekf.yaml) |
| Live Coding: Write a Kalman Filter | [`simple_kalman`](../src/simple_kalman) |
| RGB Cameras | [`robot_sensors_py/robot_sensors_py/camera_reader.py`](../src/robot_sensors_py/robot_sensors_py/camera_reader.py) |
| Depth Cameras | [`robot_sensors_py/robot_sensors_py/depth_reader.py`](../src/robot_sensors_py/robot_sensors_py/depth_reader.py) |
| Thermal Cameras | [`robot_sensors_py/robot_sensors_py/thermal_reader.py`](../src/robot_sensors_py/robot_sensors_py/thermal_reader.py) |
| LiDAR and Point Clouds | [`robot_sensors_py/robot_sensors_py/cloud_reader.py`](../src/robot_sensors_py/robot_sensors_py/cloud_reader.py) |

## Laser Scanners

| Lesson | Code |
|---|---|
| 2D and 3D Laser Scanners | [`robot_sensors_py/robot_sensors_py/scan_info.py`](../src/robot_sensors_py/robot_sensors_py/scan_info.py) |
| Commercial Laser Scanners | – |
| Hokuyo and RPLIDAR Drivers | – |
| The Livox Mid-360 Driver | – |
| Recording Scans with rosbag | [`robot_sensors_py/robot_sensors_py/sensor_math.py`](../src/robot_sensors_py/robot_sensors_py/sensor_math.py) |
| Bag Playback and RGB-D Cameras | [`robot_sensors_py/robot_sensors_py/scan_info.py`](../src/robot_sensors_py/robot_sensors_py/scan_info.py) |
| Live Coding: Find the Nearest Object with the Laser | [`simple_nearest`](../src/simple_nearest) |
| Live Coding: Record Once, Test Many Times | [`simple_bag`](../src/simple_bag) |

## Computer Vision

| Lesson | Code |
|---|---|
| cv_bridge and OpenCV | [`robot_sensors_py/robot_sensors_py/color_filter.py`](../src/robot_sensors_py/robot_sensors_py/color_filter.py) |
| What OpenCV Does | [`robot_sensors_py/robot_sensors_py/color_filter.py`](../src/robot_sensors_py/robot_sensors_py/color_filter.py) |
| Color Filtering with HSV | [`robot_sensors_py/robot_sensors_py/vision.py`](../src/robot_sensors_py/robot_sensors_py/vision.py) |
| Contours: Finding the Ball Position | [`robot_sensors_py/robot_sensors_py/color_filter.py`](../src/robot_sensors_py/robot_sensors_py/color_filter.py) |
| Live Coding: Find the Red Ball | [`simple_ball`](../src/simple_ball) |
| Live Coding: Follow the Ball | [`simple_ball`](../src/simple_ball) |
| OpenCV Filters: Cleaning the Image | [`robot_sensors_py/robot_sensors_py/image_filters.py`](../src/robot_sensors_py/robot_sensors_py/image_filters.py) |
| Edges and Circles: Finding a Shape | [`robot_sensors_py/robot_sensors_py/edge_detector.py`](../src/robot_sensors_py/robot_sensors_py/edge_detector.py) |
| Depth Images: How Far Is the Obstacle? | [`robot_sensors_py/robot_sensors_py/depth_processing.py`](../src/robot_sensors_py/robot_sensors_py/depth_processing.py) |
| Point Clouds: From Pixels to 3D Points | [`robot_sensors_py/robot_sensors_py/depth_processing.py`](../src/robot_sensors_py/robot_sensors_py/depth_processing.py) |
| Finding and Removing the Floor | [`robot_sensors_py/robot_sensors_py/depth_processing.py`](../src/robot_sensors_py/robot_sensors_py/depth_processing.py) |
| Thermal Images: Finding the Hot Spot | [`robot_sensors_py/robot_sensors_py/thermal_processing.py`](../src/robot_sensors_py/robot_sensors_py/thermal_processing.py) |
| False Color: Showing Heat to a Person | [`robot_sensors_py/robot_sensors_py/thermal_processing.py`](../src/robot_sensors_py/robot_sensors_py/thermal_processing.py) |

## Actuators and Motors

| Lesson | Code |
|---|---|
| Actuators and the DC Motor | – |
| The Brushless Motor | – |
| The Stepper Motor | – |
| The Servo Motor | – |
| The Motor Driver and PWM | – |
| From a ROS 2 Node to the Motor | – |

## Robot Dynamics

| Lesson | Code |
|---|---|
| Why a Heavy Robot Starts Slowly | – |
| Why a Robot Turns Slowly | – |
| Friction and Top Speed | – |
| From Motor Torque to Robot Acceleration | – |
| A Dynamic Model in Python | [`robot_dynamics_py/robot_dynamics_py/straight_robot.py`](../src/robot_dynamics_py/robot_dynamics_py/straight_robot.py) |
| Live Coding: Write a Robot Model in Python | [`simple_model`](../src/simple_model) |
| What Is a URDF? | [`robot_dynamics_py/launch/show_robot.launch.py`](../src/robot_dynamics_py/launch/show_robot.launch.py) |
| Dynamics in Gazebo | [`robot_dynamics_py/urdf/dynamics_robot.urdf.xacro`](../src/robot_dynamics_py/urdf/dynamics_robot.urdf.xacro) |
| Write Your First Robot: URDF to Gazebo | [`simple_robot`](../src/simple_robot) |
| Use the Model, and Its Limit | [`robot_dynamics_py/robot_dynamics_py/open_loop.py`](../src/robot_dynamics_py/robot_dynamics_py/open_loop.py) |

## Feedback and PID Control

| Lesson | Code |
|---|---|
| Feedback Control | [`robot_dynamics_py/robot_dynamics_py/closed_loop.py`](../src/robot_dynamics_py/robot_dynamics_py/closed_loop.py) |
| PID Control: What P, I and D Do | [`turtle_motion_py/turtle_motion_py/pid.py`](../src/turtle_motion_py/turtle_motion_py/pid.py) |
| PID in Python, and How to Tune It | [`turtle_motion_py/turtle_motion_py/pid_altitude.py`](../src/turtle_motion_py/turtle_motion_py/pid_altitude.py) |
| Live Coding: Write a PID Controller | [`simple_pid`](../src/simple_pid) |

## Build a Robot Driver

| Lesson | Code |
|---|---|
| Write a ROS 2 Driver for One Motor | [`diff_drive_driver_py/diff_drive_driver_py/motor_driver.py`](../src/diff_drive_driver_py/diff_drive_driver_py/motor_driver.py) |
| The Program on the Microcontroller | [`diff_drive_driver_py/firmware/motor_board/motor_board.ino`](../src/diff_drive_driver_py/firmware/motor_board/motor_board.ino) |
| Keep the Wheel Speed With PID | [`diff_drive_driver_py/firmware/motor_board_pid/motor_board_pid.ino`](../src/diff_drive_driver_py/firmware/motor_board_pid/motor_board_pid.ino) |
| From Motor Speed to Robot Speed | [`diff_drive_driver_py/diff_drive_driver_py/wheels.py`](../src/diff_drive_driver_py/diff_drive_driver_py/wheels.py) |
| A Driver for a Differential Drive Robot | [`diff_drive_driver_py/diff_drive_driver_py/diff_drive_driver.py`](../src/diff_drive_driver_py/diff_drive_driver_py/diff_drive_driver.py) |
| Publish the Odometry | [`diff_drive_driver_py/diff_drive_driver_py/diff_drive_driver.py`](../src/diff_drive_driver_py/diff_drive_driver_py/diff_drive_driver.py) |
| Project: Drive a Square | [`course_labs/course_labs/c2_project1_square.py`](../src/course_labs/course_labs/c2_project1_square.py), [`labs/c2_project1_drive_a_square.md`](../labs/c2_project1_drive_a_square.md) |
| Project Solution: Drive a Square | [`course_labs/course_labs/c2_project1_square.py`](../src/course_labs/course_labs/c2_project1_square.py) |
| Project: Write a Complete Driver | [`my_robot_driver_py/my_robot_driver_py/driver.py`](../src/my_robot_driver_py/my_robot_driver_py/driver.py), [`labs/c2_project2_robot_driver.md`](../labs/c2_project2_robot_driver.md) |
| Project Solution: Write a Complete Driver | [`my_robot_driver_py`](../src/my_robot_driver_py) |
| What Is ros2_control? | [`simple_robot_control/config/controllers.yaml`](../src/simple_robot_control/config/controllers.yaml) |
| Drive a Robot with ros2_control | [`simple_robot_control/launch/control.launch.py`](../src/simple_robot_control/launch/control.launch.py) |
| Live Coding: Set Up ros2_control from an Empty File | [`simple_control`](../src/simple_control) |

## TurtleBot3 Simulation

| Lesson | Code |
|---|---|
| Installing TurtleBot3 | – |
| Gazebo Worlds, Teleop and RViz | [`reactive_nav_py/reactive_nav_py/cmd_vel.py`](../src/reactive_nav_py/reactive_nav_py/cmd_vel.py) |
| Live Coding: Your First TurtleBot3 Node | [`simple_tb3`](../src/simple_tb3) |
| Live Coding: Build Your Own Gazebo World | [`simple_world`](../src/simple_world) |

## Reactive Obstacle Avoidance

| Lesson | Code |
|---|---|
| Reading the Laser Scan | [`reactive_nav_py/reactive_nav_py/scan_decision.py`](../src/reactive_nav_py/reactive_nav_py/scan_decision.py) |
| Obstacle Avoidance on TurtleBot3 | [`reactive_nav_py/reactive_nav_py/obstacle_avoider.py`](../src/reactive_nav_py/reactive_nav_py/obstacle_avoider.py) |
| Live Coding: Write an Obstacle Avoider | [`simple_avoider`](../src/simple_avoider) |
| Lab: Avoid Obstacles for Five Minutes | [`labs/c2_lab2_reactive_avoidance.md`](../labs/c2_lab2_reactive_avoidance.md) |

## Bug Algorithms

| Lesson | Code |
|---|---|
| A Goal Behind an Obstacle | [`bug_algorithms_py/bug_algorithms_py/bug_common.py`](../src/bug_algorithms_py/bug_algorithms_py/bug_common.py) |
| Bug0, and Why It Can Loop | [`bug_algorithms_py/bug_algorithms_py/bug0_logic.py`](../src/bug_algorithms_py/bug_algorithms_py/bug0_logic.py) |
| Live Coding: Write Bug0 | [`simple_bug0`](../src/simple_bug0) |
| Bug1: Go Around Once, Then Leave | [`bug_algorithms_py/bug_algorithms_py/bug1_logic.py`](../src/bug_algorithms_py/bug_algorithms_py/bug1_logic.py) |
| Live Coding: Write Bug1 | [`simple_bug1`](../src/simple_bug1) |
| Bug2: Follow the Line to the Goal | [`bug_algorithms_py/bug_algorithms_py/bug2_logic.py`](../src/bug_algorithms_py/bug_algorithms_py/bug2_logic.py) |
| Live Coding: Write Bug2 | [`simple_bug2`](../src/simple_bug2) |
| Bug1 or Bug2? | [`bug_algorithms_py/bug_algorithms_py/bug1_logic.py`](../src/bug_algorithms_py/bug_algorithms_py/bug1_logic.py), [`course_worlds/worlds/spiral_arena.sdf`](../src/course_worlds/worlds/spiral_arena.sdf), [`course_worlds/worlds/comb_arena.sdf`](../src/course_worlds/worlds/comb_arena.sdf) |
| Follow a Wall with a Laser | [`bug_algorithms_py/bug_algorithms_py/bug_common.py`](../src/bug_algorithms_py/bug_algorithms_py/bug_common.py) |
| The Bug2 Node: States | [`bug_algorithms_py/bug_algorithms_py/bug2_logic.py`](../src/bug_algorithms_py/bug_algorithms_py/bug2_logic.py) |
| Run Bug2 on TurtleBot3 | [`bug_algorithms_py/bug_algorithms_py/bug_node.py`](../src/bug_algorithms_py/bug_algorithms_py/bug_node.py) |
| Lab: Bug2 Around the Cup | [`labs/c2_lab3_bug2.md`](../labs/c2_lab3_bug2.md) |

## Course Conclusion

| Lesson | Code |
|---|---|
| Course Conclusion | – |
| Final Project: Simple Avoidance Against Bug2 | [`labs/c2_final_project.md`](../labs/c2_final_project.md) |
