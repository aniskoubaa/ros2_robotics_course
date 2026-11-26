# Course 2, Lab 1: drive the turtle to a goal

**Goal:** your program drives the turtlesim robot to any point you give it, and then around a
square, using only its pose and two proportional (P) controllers.

**Lessons it applies:** 1d (cmd_vel and pose topics), 1e (pose and distance), 1f (go to goal),
1g (proportional and feedback control), 1h (patterns built from goals).

**You will write:** four small functions (TODO 1–4) in
`src/course_labs/course_labs/c2_lab1_go_to_goal.py`.
**You will submit:** `labs/submission/c2_lab1/REPORT.md` and your monitor results.

| Part | What | Time |
|---|---|---|
| A | TODO 1–3, then one goal | 40 min |
| B | Change the gains and measure | 30 min |
| C | TODO 4: a square of four goals | 30 min |
| D | Questions | 20 min |

## Before you start

- The course repository is built in `~/ros2_ws` (see `docs/setup.md`), and every terminal has
  run `source ~/ros2_ws/install/setup.bash`.
- You know `ros2 topic echo` and `ros2 run` (course 1, module 7).

Turtlesim's window is 11 × 11 m. The turtle starts at (5.54, 5.54), facing east (θ = 0).

## The controller

Twenty times per second:

```
distance       = how far the goal is
heading error  = (direction to the goal) - theta            wrapped to -180..180 degrees
w = K_ANGULAR * heading error                               limited to MAX_ANGULAR
v = K_LINEAR  * distance                                    limited to MAX_LINEAR
    but v = 0 while |heading error| > 45 degrees            (turn first, then drive)
stop when distance < 0.1 m
```

The command is **proportional to the error**: far away means fast, close means slow. This is
feedback: every new pose changes the command.

## Part A: one goal (40 min)

**TODO 1 `distance(x, y, gx, gy)`**: Pythagoras, one line.

**TODO 2 `angle_wrap(a)`**: the turtle faces 170° and the goal is at −170°. Then
(−170) − 170 = −340°: "turn right almost a full circle". The right answer is +20°: "turn left a
little". One line: `math.atan2(math.sin(a), math.cos(a))`.

**TODO 3 `go_to_goal_command(x, y, theta, gx, gy)`**: follow the five steps in the comment.

Check your functions without the simulator:

```bash
cd ~/ros2_ws/src/ros2_robotics_course
./course check c2_lab1          # or: python3 -m pytest labs/tests/test_c2_lab1.py
```

TODO 1–3 must pass (TODO 4 fails until Part C). Then run it:

```bash
ros2 run turtlesim turtlesim_node                    # terminal 1
ros2 run course_labs c2_lab1_monitor 8 8             # terminal 2: measures the run
ros2 run course_labs c2_lab1_go_to_goal 8 8          # terminal 3: your program
```

**What you should see:** the turtle turns on the spot toward (8, 8), drives, slows down near the
goal and stops. Terminal 3 prints `GOAL (8.0, 8.0) reached`. Two seconds later the monitor prints
its summary and saves `c2_lab1_run_<time>.txt` and `.csv` (in the folder where you started it, or
in `$COURSE_LAB_DIR`). With the reference values (measured on ROS 2 Jazzy) the run takes about
4 s, the path is about 3.4 m (the straight line is 3.45 m), and the final error is about 0.10 m:
the program stops as soon as it is closer than `TOLERANCE`.

## Part B: change the gains (30 min)

You do not need to rebuild after editing (the workspace is built with `--symlink-install`).
Reset the turtle between runs: `ros2 service call /reset std_srvs/srv/Empty`.

Run the goal (8, 8) four times and copy each monitor summary into the report:

| Run | K_LINEAR | K_ANGULAR | MAX_LINEAR |
|---|---|---|---|
| B1 | 1.0 | 4.0 | 2.0 (reference) |
| B2 | 0.3 | 4.0 | 2.0 |
| B3 | 1.0 | 0.5 | 2.0 |
| B4 | 1.0 | 4.0 | 2.0, with `AIM_FIRST = math.radians(180)` (never turn first) |

**Predict before you run:** which run is slowest? Which run draws a curved path instead of a
straight line?

## Part C: a square (30 min)

**TODO 4 `square_waypoints(x0, y0, side)`**: return the four corners, counter-clockwise, and end
at the start. Then:

```bash
ros2 service call /reset std_srvs/srv/Empty
ros2 run course_labs c2_lab1_monitor 2 2
ros2 run course_labs c2_lab1_go_to_goal square 2 2 6
```

The turtle goes to (8, 2), (8, 8), (2, 8) and back to (2, 2). Each corner prints `GOAL (...)
reached`, and the last line is `ALL GOALS reached`. After a reset the turtle starts at
(5.54, 5.54): 4.3 m to the first corner, then three sides of 6 m, so the whole path is about
22 m and the run takes about 20 s.

## Troubleshooting

| Problem | Cause and fix |
|---|---|
| `Package 'course_labs' not found` | The terminal has not sourced the workspace: `source ~/ros2_ws/install/setup.bash`. |
| The turtle does not move | TODO 3 still returns `v = 0.0, w = 0.0`. Run `./course check c2_lab1`. |
| The turtle spins forever near the goal | The heading error is not wrapped (TODO 2), or the tolerance is too small for your gains. |
| The turtle hits the wall | It stops there: turtlesim clamps the pose at the border. Check the sign of `w`. |
| The monitor prints `no motion seen` | Start the monitor **before** your program, in the same `ROS_DOMAIN_ID`. |

## Completion criterion

`./course check c2_lab1` passes all checks, the monitor shows `goal reached YES` for (8, 8), and
the square run ends with `ALL GOALS reached`. Fill in `labs/submission/c2_lab1/REPORT.md`.
