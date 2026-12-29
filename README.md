# ROS 2 Robotics Course — the code

All the code of the three-course ROS 2 program by Anis Koubaa:

1. **ROS 2 Foundations**: nodes, topics, services, parameters, launch files, Python and C++.
2. **Motion, Perception and Control**: turtlesim motion, sensors, laser scans, OpenCV, motors,
   robot dynamics, PID, robot drivers and ros2_control, TurtleBot3 in Gazebo, obstacle avoidance
   and the Bug algorithms. **[Every lesson and its code](docs/course2_lessons.md)**.
3. **Map-Based Navigation**: TF2, URDF and Xacro, a robot in Gazebo, SLAM, Nav2, path
   planning and behavior trees.

Every program here is the one you see in the lessons and in the demo videos. Every program was
built and run on **ROS 2 Jazzy** (Ubuntu 24.04, Gazebo Harmonic) before it was published. The
numbers in the package READMEs were measured on those runs.

## 1. Install (once, 10–40 minutes)

You need **Ubuntu 24.04**: a real installation, or WSL2 on Windows 11 (see
[docs/setup.md](docs/setup.md)). The course workspace is `~/ros2_ws`:

```bash
mkdir -p ~/ros2_ws/src
cd ~/ros2_ws/src
git clone https://github.com/aniskoubaa/ros2_robotics_course.git
cd ros2_robotics_course
./install.sh
```

Type your password when asked. The installer:

1. checks the UTF-8 locale and adds the official ROS 2 package repository (`ros2-apt-source`),
2. installs ROS 2 Jazzy, Gazebo Harmonic, TurtleBot3, Nav2, SLAM Toolbox and the tools,
3. runs `rosdep` for every dependency our packages declare,
4. builds the workspace with `colcon build`,
5. adds one line to `~/.bashrc` so every new terminal is ready,
6. runs `./check_setup.sh`, which starts two nodes and a Gazebo world and **drives the robot**.

When it ends with **`ALL GOOD`**, close the terminal and open a new one.

Already have ROS 2 Jazzy? Clone into `~/ros2_ws/src` and build by hand:

```bash
cd ~/ros2_ws
rosdep install -i --from-paths src -y
colcon build --symlink-install
source install/setup.bash
```

## 2. Try it

```bash
ros2 run ros2_basics_py talker          # terminal 1
ros2 run ros2_basics_py listener        # terminal 2
```

```bash
./course sim bug                         # terminal 1: Gazebo, the bug arena
ros2 run bug_algorithms_py bug2 --ros-args -p goal_x:=5.0 -p goal_y:=0.0   # terminal 2
```

## 3. The packages

| Package | Language | What is inside | Course · module |
|---|---|---|---|
| [`course_interfaces`](src/course_interfaces) | msg/srv | `IoTSensor.msg`, `AddTwoInts.srv`, `AddThreeInts.srv`, `RectangleArea.srv`, `SensorStats.srv` | 1 · 7–8 |
| [`ros2_basics_py`](src/ros2_basics_py) | Python | `hello_world`, `talker`, `listener`, `param_talker`, `iot_publisher`/`iot_subscriber`, `add_two_ints_server`/`client`, `rectangle_server`/`client`; launch files in Python, XML and YAML | 1 · 5–9 |
| [`ros2_basics_cpp`](src/ros2_basics_cpp) | C++ | `hello_world`, `talker`, `listener`, `add_two_ints_server`/`client`, `iot_subscriber` | 1 · 7–8 |
| [`turtle_motion_py`](src/turtle_motion_py) | Python | `mover`, `mover_timed`, `pose_reader`, `move_rotate`, `go_to_goal`, `spiral`, `grid`, PID: `drone_altitude`, `pid_altitude` | 2 · Moving the Turtle; Feedback and PID Control |
| [`turtle_motion_cpp`](src/turtle_motion_cpp) | C++ | `mover_timed`, `go_to_goal` | 2 · Moving the Turtle |
| [`simple_turtle`](src/simple_turtle) | Python | live coding: `move` and `rotate` from small functions, then a triangle (`draw`) and cleaning the floor in lanes (`clean`) | 2 · Moving the Turtle |
| [`robot_sensors_py`](src/robot_sensors_py) | Python | `odom_reader`, `imu_reader`, `scan_info`, `color_filter` (OpenCV); `camera_world.launch.py` | 2 · Sensors and State Estimation; Laser Scanners; Computer Vision |
| [`simple_gyro`](src/simple_gyro) | Python | live coding: the TurtleBot3 turns 90 degrees with its gyroscope, then the error at rest is measured and subtracted (`turn`) | 2 · Sensors and State Estimation |
| [`simple_kalman`](src/simple_kalman) | Python | live coding: a Kalman filter in one dimension, `predict` and `update` (`filter`), with a car, a tunnel and ice in a small window (`road`) | 2 · Sensors and State Estimation |
| [`simple_nearest`](src/simple_nearest) | Python | live coding: the nearest object with the laser, `nearest_beam`, `beam_angle`, `to_point`, and a red ball in RViz (`nearest`) | 2 · Laser Scanners |
| [`simple_bag`](src/simple_bag) | Python | live coding: record a drive with rosbag, and test a node with the recording (`smallest`) | 2 · Laser Scanners |
| [`simple_ball`](src/simple_ball) | Python | live coding: the red ball in the camera image, `red_mask`, `largest_blob`, `draw` (`find`), then the robot turns to the ball (`follow`) | 2 · Computer Vision |
| [`robot_dynamics_py`](src/robot_dynamics_py) | Python | `run_model` (force, friction, speed, position in small time steps), `open_loop` (the force from the model), `closed_loop` (the same force with feedback), `robot_sim` (`/cmd_vel` in, `/odom` out) | 2 · Robot Dynamics; Feedback and PID Control |
| [`simple_model`](src/simple_model) | Python | live coding: a small model of a robot, `acceleration`, `step`, `run`, and the speed curves of a light and a heavy robot (`model`) | 2 · Robot Dynamics |
| [`simple_robot`](src/simple_robot) | URDF | hands-on: write a simple robot, see it in RViz (`view.launch.py`), and drive it in Gazebo (`gazebo.launch.py`) | 2 · Robot Dynamics |
| [`simple_pid`](src/simple_pid) | Python | live coding: a PID controller that holds a small drone at 10 meters, P, then D, then I (`pid`), and the drone with its altitude curve (`drone`) | 2 · Feedback and PID Control |
| [`diff_drive_driver_py`](src/diff_drive_driver_py) | Python | `motor_driver`, `diff_drive_driver`, `sim_board` (a simulated motor board); two Arduino programs | 2 · Build a Robot Driver |
| [`my_robot_driver_py`](src/my_robot_driver_py) | Python | `driver`: **you** write it in project `c2_project2` | 2 · Build a Robot Driver |
| [`simple_robot_control`](src/simple_robot_control) | URDF, YAML | the simple robot with ros2_control: mock hardware first, then Gazebo, with the same controllers (`control.launch.py`) | 2 · Build a Robot Driver |
| [`simple_control`](src/simple_control) | URDF, YAML | live coding: set up ros2_control with three small files, mock hardware, two controllers (`control.launch.py`) | 2 · Build a Robot Driver |
| [`simple_tb3`](src/simple_tb3) | Python | live coding: the first TurtleBot3 node, `send_speed`, `distance_driven`, `drive`: one meter, then stop (`drive`) | 2 · TurtleBot3 Simulation |
| [`simple_world`](src/simple_world) | SDF | live coding: your own Gazebo world with a floor, a wall and a box that falls, then the TurtleBot3 in it (`world.launch.py`) | 2 · TurtleBot3 Simulation |
| [`course_worlds`](src/course_worlds) | worlds | five Gazebo arenas with a TurtleBot3: obstacles, a box, a cup and a closed room, a spiral, a comb (`tb3_world.launch.py world:=...`) | 2 · Reactive Obstacle Avoidance; Bug Algorithms |
| [`reactive_nav_py`](src/reactive_nav_py) | Python | `scan_decision` (prints drive, turn or stop from the scan), `obstacle_avoider` (sectors, hysteresis, stops on unknown or stale scans), `fake_scan` | 2 · Reactive Obstacle Avoidance |
| [`reactive_nav_cpp`](src/reactive_nav_cpp) | C++ | `obstacle_avoider`, same rules | 2 · Reactive Obstacle Avoidance |
| [`simple_avoider`](src/simple_avoider) | Python | live coding: a short obstacle avoider from three small functions, `nearest`, `decide` and `move` (`avoider`) | 2 · Reactive Obstacle Avoidance |
| [`bug_algorithms_py`](src/bug_algorithms_py) | Python | `bug0`, `bug1`, `bug2` with RViz markers (m-line, hit and leave points, path) | 2 · Bug Algorithms |
| [`simple_bug0`](src/simple_bug0) | Python | live coding: Bug0 from two measurements, two behaviors and one switch (`bug0`); it reaches the goal in `box_arena` and loops in `bug_arena` | 2 · Bug Algorithms |
| [`simple_bug1`](src/simple_bug1) | Python | live coding: `simple_bug0` plus the memory of one lap (`bug1`); it reaches the goal behind the cup in `bug_arena`, and says `NO WAY` for the closed room | 2 · Bug Algorithms |
| [`simple_bug2`](src/simple_bug2) | Python | live coding: `simple_bug0` plus the line to the goal and one hit point (`bug2`); it reaches the goal behind the cup in `bug_arena` without a full lap, and says `NO WAY` for the closed room | 2 · Bug Algorithms |
| [`tf2_examples_py`](src/tf2_examples_py) | Python | `static_broadcaster`, `dynamic_broadcaster`, `point_listener`, `rpy_quaternion`, `turtle_follow.launch.py` | 3 · 1 |
| [`riotu_description`](src/riotu_description) | URDF/Xacro | the riotu robot: URDF → Xacro → Gazebo; `display.launch.py`, `sim.launch.py`, `check_model` | 3 · 2–4 |
| [`nav2_goals_py`](src/nav2_goals_py) | Python | `mapping.launch.py`, `navigation.launch.py`, `set_initial_pose`, `go_to_goal`, `waypoints`, `nav_metrics`, a saved map | 3 · 5–6 |
| [`path_planning_py`](src/path_planning_py) | Python | BFS, Dijkstra and A* (`plan_grid`), `grid_planner` on a real map | 3 · 7 |
| [`behavior_trees`](src/behavior_trees) | BT XML | Nav2 trees: fallback recovery, a recovery subtree, replanning by distance | 3 · 8 |
| [`course_labs`](src/course_labs) | Python | lab starters (your code goes here), monitors | labs |

Packages with a name like `simple_...` are the small programs that we write in the live coding
videos. For course 2, [docs/course2_lessons.md](docs/course2_lessons.md) lists every lesson in
order, with its code.

Each package has its own README: how to run it, what you should see, and what was measured.

## 4. The labs

Each lab is about 2 hours. You write **small functions** (5–15 lines each, marked `TODO`) in
`src/course_labs/course_labs/`. The rest is already written and explained in comments.

| Lab | You build | Guide |
|---|---|---|
| `c1_lab1` | Talking nodes: a custom message, a publisher, a subscriber, a service and a launch file | [labs/c1_lab1_talking_nodes.md](labs/c1_lab1_talking_nodes.md) |
| `c2_lab1` | Go to goal in turtlesim with a P-controller, then a square | [labs/c2_lab1_turtle_go_to_goal.md](labs/c2_lab1_turtle_go_to_goal.md) |
| `c2_project1` | A small project: your own robot driver drives a square of 1 m | [labs/c2_project1_drive_a_square.md](labs/c2_project1_drive_a_square.md) |
| `c2_project2` | A larger project: write the complete ROS 2 driver of a new robot, from its data sheet | [labs/c2_project2_robot_driver.md](labs/c2_project2_robot_driver.md) |
| `c2_lab2` | A TurtleBot3 that avoids obstacles for 5 minutes without a bump | [labs/c2_lab2_reactive_avoidance.md](labs/c2_lab2_reactive_avoidance.md) |
| `c2_lab3` | Bug2: the m-line, hit and leave points, and an unreachable goal | [labs/c2_lab3_bug2.md](labs/c2_lab3_bug2.md) |
| Final project of course 2 | Simple avoidance against Bug2: 36 measured runs in the same worlds, and a report | [labs/c2_final_project.md](labs/c2_final_project.md) |
| `c3_lab1` | TF2 frames of the riotu robot: a broadcaster and a listener | [labs/c3_lab1_tf2_and_urdf.md](labs/c3_lab1_tf2_and_urdf.md) |
| `c3_lab2` | Build a map, save it, and navigate to three goals; record success and time | [labs/c3_lab2_map_and_navigate.md](labs/c3_lab2_map_and_navigate.md) |

Course 3 also has three short module exercises (URDF, Xacro plugins, grid search) in
[labs/exercises](labs/exercises).

## 5. The `course` command

| Command | What it does |
|---|---|
| `./course sim turtle\|world\|camera\|avoid\|bug\|driver\|riotu\|map\|nav` | start a simulator (add `nogui` on a weak PC, `rviz` to add RViz) |
| `./course teleop` | drive the TurtleBot3 with the keyboard (`./course teleop turtle` for turtlesim) |
| `./course check c2_lab2` | **test your lab code without the simulator** |
| `./course monitor c2_lab2` | measure a live run for your report |
| `./course run <package> <program>` | same as `ros2 run` |
| `./course build` | rebuild the workspace (after you add a file) |
| `./course stop` | stop everything the course started |
| `./course doctor` | check the installation again |
| `./course submit c2_lab2 <ID>` | pack your lab into `~/c2_lab2_<ID>.zip` |

## 6. Help

- [docs/course2_lessons.md](docs/course2_lessons.md): course 2, every lesson and its code.
- [docs/setup.md](docs/setup.md): Ubuntu, WSL2, and a step-by-step manual install.
- [docs/cheatsheet.md](docs/cheatsheet.md): the commands of the course on one page.
- [docs/troubleshooting.md](docs/troubleshooting.md): the problems students meet, and the fixes.

## License

Copyright (c) 2026 Anis Koubaa. Licensed under
[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). See [LICENSE](LICENSE).
