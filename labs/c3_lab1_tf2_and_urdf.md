# Course 3, Lab 1: frames of a real robot (TF2 and URDF)

**Goal:** your program finds the closest obstacle around the riotu robot in Gazebo and gives
its position in the `odom` frame, computed by hand with the frame formulas and checked
against TF2. Then you add a sensor to the robot model and see its new frame in the TF tree.

**Lessons it applies:** 1a (frames and transforms), 1b (TF2 tools and the tree),
1c (static transforms and quaternions), 2b–2d (links and joints), 3a–3c (the riotu robot),
4b–4c (Xacro and Gazebo).

**You will write:** five small functions (TODO 1–5) in
`src/course_labs/course_labs/c3_lab1_frames.py`, two words in
`src/course_labs/course_labs/c3_lab1_obstacle_locator.py` (TODO 6), and one joint in
`labs/c3_lab1/riotu_with_sonar.urdf.xacro` (TODO 7).
**You will submit:** `labs/submission/c3_lab1/REPORT.md` and your monitor results.

| Part | What | Time |
|---|---|---|
| A | TODO 1–5: frame arithmetic, checked without the simulator | 40 min |
| B | TODO 6: the TF2 lookup, then a live run with the monitor | 40 min |
| C | TODO 7: a rear sonar in the URDF, seen in the TF tree | 30 min |
| D | Questions | 10 min |

## Before you start

- The course repository is built in `~/ros2_ws` (see `docs/setup.md`), and every terminal has
  run `source ~/ros2_ws/install/setup.bash`.
- `ros2 launch riotu_description sim.launch.py` starts Gazebo with the riotu robot
  (course 3, module 4). On a weak computer add `gui:=false`.

The riotu robot: body 0.4 × 0.2 × 0.1 m, wheels 0.30 m apart, radius 0.1 m. Its LiDAR
(`riotu_lidar_link`) sits 0.15 m in front of the body centre and sees 180 degrees in front
(720 beams, 0.1 to 30 m). The drive plugin moves the frame `chassis` in `odom`.

```
odom ──> chassis ──> base_link ──> riotu_lidar_link     (laser)
                         ├──────> riotu_camera_link
                         ├──────> left_wheel_link / right_wheel_link
                         └──────> sonar_link            (you add it in Part C)
```

## Part A: frame arithmetic (40 min)

**TODO 1 `yaw_to_quaternion(yaw)`** and **TODO 2 `quaternion_to_yaw(x, y, z, w)`**: the two
formulas of lesson 1c. A rotation about z only has x = y = 0.

**TODO 3 `beam_to_point(distance, angle)`**: a laser beam is polar (distance, angle);
the point is Cartesian, in the laser frame: x ahead, y to the left.

**TODO 4 `transform_point_2d(point, translation, yaw)`**: lesson 1a. The point is given in the
child frame; translation and yaw are the pose of the child frame in the parent frame.
Rotate first, then translate.

**TODO 5 `closest_valid_beam(...)`**: the shortest beam that is a real measurement. NaN, inf,
and values outside [range_min, range_max] are not obstacles. If no beam is valid, return
`None`: an empty scan means "unknown", never "clear".

Check without the simulator:

```bash
cd ~/ros2_ws/src/ros2_robotics_course
./course check c3_lab1          # or: python3 -m pytest labs/tests/test_c3_lab1.py
```

TODO 1–5 must pass. TODO 6 and 7 fail until Parts B and C.

## Part B: the TF2 lookup and a live run (40 min)

**TODO 6.** The node asks TF2 for the pose of the laser frame in the `odom` frame:

```python
tf = self.buffer.lookup_transform(target_frame, source_frame, Time())
```

Which is the target and which is the source? (Lesson 1b: `tf2_echo odom base_footprint` prints
the pose of `base_footprint` in `odom`.) The laser frame name is in `scan.header.frame_id`.

Run it (three terminals, `source ~/ros2_ws/install/setup.bash` in each):

```bash
ros2 launch riotu_description sim.launch.py rviz:=true        # terminal 1
ros2 run course_labs c3_lab1_obstacle_locator                 # terminal 2
ros2 run course_labs c3_lab1_monitor 30                       # terminal 3: 30 s
```

While the monitor runs, turn the robot (terminal 4):

```bash
ros2 topic pub -r 10 /cmd_vel geometry_msgs/msg/TwistStamped "{twist: {angular: {z: 0.5}}}"
# Ctrl-C, then stop it: Gazebo keeps the last command until it gets a new one
ros2 topic pub --once /cmd_vel geometry_msgs/msg/TwistStamped "{}"
```

**What you should see.** Terminal 2 prints once per second a line like

```
closest 1.18 m at -0.85 rad -> odom by hand (0.93, -0.88), TF2 (0.93, -0.88)
```

At the start the closest obstacle is the blue box, front right of the robot (about 1.2 m).
"By hand" and "TF2" agree. While the robot turns, the angle in the laser frame changes, but
the point in `odom` stays on the box: the obstacle does not move, only the robot does.
In RViz, add a *PointStamped* display on `/closest_obstacle` to see it.
The monitor prints `part A+B (locator): PASS` when your points agree with its own TF2
computation (mean error below 2 cm). Measured on ROS 2 Jazzy with the reference solution:
875 points in 15 s, mean error 0.0012 m.

## Part C: a rear sonar (30 min)

**TODO 7.** Open `labs/c3_lab1/riotu_with_sonar.urdf.xacro`. It includes the whole robot and adds
a link `sonar_link`, but no joint. Add a **fixed** joint `sonar_joint`: parent `base_link`, child
`sonar_link`, on the back face of the body (x = −0.2 m), 5 cm above the body centre
(z = 0.05 m), looking backwards (yaw = π: write `rpy="0 0 ${pi}"`).

```bash
cd ~/ros2_ws/src/ros2_robotics_course/labs/c3_lab1
xacro riotu_with_sonar.urdf.xacro > /tmp/sonar.urdf && check_urdf /tmp/sonar.urdf
```

Before TODO 7, `check_urdf` refuses the model: it has two root links. After it, the tree lists
`sonar_link` under `base_link`. Then start the robot with your model and check the frame:

```bash
ros2 launch riotu_description sim.launch.py model:=$PWD/riotu_with_sonar.urdf.xacro rviz:=true
ros2 run tf2_ros tf2_echo base_link sonar_link
ros2 run course_labs c3_lab1_monitor 20        # with the locator running: both parts
```

`tf2_echo` should print translation `[-0.200, 0.000, 0.050]` and a yaw of 180 degrees. In RViz
the green box sits on the back of the robot, and its red x axis points backwards.

## Part D: questions

Answer them in the report: why must an empty scan not mean "clear"; what changes in the
`odom` point and in the laser point when the robot turns; what happens to TF if two joints give
`sonar_link` two parents.

## Completion

- `./course check c3_lab1` passes all checks.
- The monitor prints `PASS` for both parts. Keep its file `c3_lab1_run_<time>.txt`.
- `labs/submission/c3_lab1/REPORT.md` is filled in.

## Troubleshooting

| Symptom | Cause and fix |
|---|---|
| `NotImplementedError: TODO 5` | A TODO in `c3_lab1_frames.py` is not written yet. |
| `waiting for TF: "TODO_target" ...` | TODO 6 is not done. |
| `waiting for TF: "odom" ... does not exist` for more than a few seconds | Gazebo is not running, or the bridge is not up: `ros2 topic list` must show `/tf` and `/odom`. |
| No line at all from the locator | No scan: `ros2 topic hz /riotu/scan` should give about 30 Hz. The world must load the sensors system (it does in `riotu_world.sdf`). |
| The robot keeps turning after Ctrl-C | Gazebo's drive plugin keeps the last command. Send the empty message shown above. |
| `check_urdf`: two root links | The sonar joint is missing or its child is not `sonar_link`. |
| `xacro: ... riotu_description not found` | Source the workspace: `source ~/ros2_ws/install/setup.bash`. |
