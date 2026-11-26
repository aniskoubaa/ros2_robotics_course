# course_worlds: the Gazebo arenas of course 2 (modules 7 and 8)

Two small worlds for a TurtleBot3 Burger on ROS 2 Jazzy and Gazebo Harmonic, and one launch
file that starts everything.

```bash
ros2 launch course_worlds avoid_world.launch.py              # module 7: obstacle avoidance
ros2 launch course_worlds bug_world.launch.py                # module 8: the Bug algorithms
ros2 launch course_worlds bug_world.launch.py gui:=false     # no Gazebo window (a weak PC)
ros2 launch course_worlds bug_world.launch.py rviz:=true     # also RViz: laser, robot, /bug_markers
```

| World | What is in it | Used by |
|---|---|---|
| `avoid_arena` | A 6 m × 6 m room, eight obstacles (boxes, cylinders) and a narrow passage of 0.8 m. The robot starts at (0, 0) facing a cylinder 0.9 m ahead. | lesson 7b, Lab `c2_lab2`, demo `c2_m7` |
| `bug_arena` | The **cup** of lesson 8a (open toward the start, walls 0.5 m thick) between S = (0, 0) and G = (5, 0), and a **closed room** (1.2 m × 1.2 m) around (0, 3.2) for the unreachable goal. Floor pads mark S and the two goals. | lessons 8a–8d, Lab `c2_lab3`, demo `c2_m8` |

![bug arena](../../labs/images/c2_bug_arena.png)

## What the launch file starts

`tb3_world.launch.py world:=<name> gui:= rviz:= x:= y:= yaw:=` starts, in order:

1. the Gazebo server with `worlds/<name>.sdf` (and the window when `gui:=true`, with the camera
   of `config/gazebo_<name>.config`, looking down on the arena);
2. the Burger at the world origin facing +x, so the `odom` frame is the world frame and a goal
   given in metres in the world is the same goal in `/odom`;
3. `robot_state_publisher` (the fixed frames of the Burger);
4. the `ros_gz_bridge` of `turtlebot3_gazebo` (`/scan`, `/odom`, `/tf`, `/imu`, `/clock`,
   `/joint_states`, `/cmd_vel` as `TwistStamped`), plus `/ground_truth`;
5. RViz with `rviz/<name>.rviz` when `rviz:=true`.

The robot is a copy of the official Burger model with two changes, taken from the EE 414 house
lab: a `/ground_truth` odometry topic from Gazebo (only the lab monitors use it; a real robot
has none), and gentler acceleration limits (0.2 m/s², 0.5 rad/s²), which keep `/odom` within a
few centimetres of the truth instead of slipping at every start and stop.

The worlds write the ground plane and the sun themselves: nothing is downloaded, so they also
start in a lab without internet.

## Tests

`colcon test --packages-select course_worlds` parses both worlds and checks the geometry the
lessons rely on (the cup's opening faces the start, the room is closed).
