# Course 2, Final Project: reactive avoidance against Bug2, on the same worlds

**Course:** ROS 2 Motion, Perception and Control (course 2)
**Effort:** about 12–16 hours over 4 weeks, alone or in pairs
**Stack:** ROS 2 Jazzy, Ubuntu 24.04, Gazebo Harmonic, TurtleBot3 Burger (`jazzy` branches)
**Lessons it applies:** *Go to Goal*, and the modules *TurtleBot3 Simulation*, *Reactive Obstacle
Avoidance* and *Bug Algorithms*. Do the labs `c2_lab1`, `c2_lab2` and `c2_lab3` first.

## 1. Brief

Two controllers can bring a TurtleBot3 from a start to a goal through obstacles:

- **Method R — reactive goal seeking.** Every scan, decide from the current reading only:
  drive toward the goal with the P-controller of the lesson *Go to Goal* while the front
  sector is CLEAR; when it is BLOCKED or UNKNOWN, apply the avoidance rule of the lesson
  *Obstacle Avoidance on TurtleBot3*
  (package `reactive_nav_py`). No memory, no plan.
- **Method B — Bug2** (package `bug_algorithms_py`, executable `bug2`): follow the M-line; on an
  obstacle, follow its boundary until the M-line is met again closer to the goal.

You run both on the **same** worlds, starts and goals, several times each, record every
run with the run monitor of this course (`course_labs`), and explain the differences with
evidence: which method reaches the goal more often, faster, with a shorter path, with
more clearance, and why it fails when it fails.

The question the report must answer: **"For which situations would you choose each
method, and what did your measurements show that the lessons did not?"**

## 2. What you are given

| Item | Where |
|---|---|
| Reactive avoidance node and its sector rules (valid / no-return / invalid; CLEAR / BLOCKED / UNKNOWN; scan watchdog) | `ros2_robotics_course/src/reactive_nav_py` (`ros2 run reactive_nav_py obstacle_avoider`) |
| Bug2 node (goal in the **odom** frame) | `ros2_robotics_course/src/bug_algorithms_py` (`ros2 run bug_algorithms_py bug2 --ros-args -p goal_x:=… -p goal_y:=…`) |
| Go-to-goal P-controller with angle wrapping | `ros2_robotics_course/src/turtle_motion_py/turtle_motion_py/robot_pose.py` (`go_to_goal_speeds`, `normalize_angle`) |
| Velocity publisher that publishes the type `/cmd_vel` carries (TwistStamped on the Jazzy TurtleBot3) | `ros2_robotics_course/src/reactive_nav_py/reactive_nav_py/cmd_vel.py` (`CmdVel`) |
| The worlds, with a robot that also publishes `/ground_truth` | `ros2_robotics_course/src/course_worlds` (`bug_world.launch.py`, `avoid_world.launch.py`) |
| Run monitor (reached, time, true path length, clearance, close calls, bumps) | `ros2_robotics_course/src/course_labs` (`ros2 run course_labs c2_lab3_monitor --goal X Y --minutes M`) |
| The wall for world W3 | `labs/c2_final_project_wall.sdf` |

The obstacle avoider of the lessons has no goal: it wanders and avoids. Building Method R
(milestone 2) means adding the goal, not rewriting the avoidance.

## 3. Worlds, starts and goals

All runs use the course worlds: the robot starts at the world origin facing +x, so the
`odom` frame is the world frame and a goal is the same in both. Both nodes and the monitor
take these coordinates.

| World | Launch (terminal 1) | Run | Goal | What it tests |
|---|---|---|---|---|
| W1 bug arena | `ros2 launch course_worlds bug_world.launch.py` | W1-a | (5.0, 0.0) | the cup between S and G |
| | | W1-b | (0.0, 3.2) | a goal inside the closed room: unreachable |
| W2 avoidance arena | `ros2 launch course_worlds avoid_world.launch.py` | W2-a, W2-b, W2-c | three goals you choose (below) | obstacles, and the 0.8 m passage |
| W3 avoidance arena + wall | W2 launch, then `ros2 run ros_gz_sim create -file ~/ros2_ws/src/ros2_robotics_course/labs/c2_final_project_wall.sdf -name project_wall -x X -y Y -z 0.25` | W3-c | the goal of W2-c | the W2-c route closed by a wall you place |

The room of W2 goes from -3 m to 3 m in x and in y. Choose the W2 goals in free space, at least
0.4 m from every wall and obstacle, each at least 2.5 m from the start, one of them behind
the cylinder 0.9 m in front of the robot. Drive to each goal once with teleop before the
measured runs, and give the coordinates (and the wall position of W3) in the report.

**Repetitions:** 3 runs per (run, method): 6 runs × 2 methods × 3 = **36 runs**. Restart the
launch file between runs (the robot must start from the origin, at rest). Time limit:
**4 minutes** per run (Bug2 needs about 2 minutes for the cup). Goal tolerance: **0.20 m**.

## 4. Metrics (measured by the run monitor)

| Metric | Definition |
|---|---|
| success | the monitor says `reached YES`: within 0.20 m of the goal by `/ground_truth`, before the time limit, with 0 bumps. For W1-b (unreachable) a success is a robot that **stops and reports** before the limit |
| time (s) | from the start of the monitor to arrival, or to the end of the run |
| path length (m) | the true distance driven (from `/ground_truth`) |
| path ratio | path length ÷ straight-line distance (1.0 = straight); you compute it |
| clearance (m) | the smallest **valid** laser reading of the run (nan, inf and values below `range_min` never count) |
| close calls | how many times the clearance dropped below 0.20 m |
| bumps | how many times the robot was told to drive but did not really move for 1.5 s: it is pushing a wall |

## 5. Running one run

```bash
# terminal 1: the world (restart for every run)
cd ~/ros2_ws && source install/setup.bash
ros2 launch course_worlds bug_world.launch.py

# terminal 2: the monitor FIRST (it only listens)
ros2 run course_labs c2_lab3_monitor --goal 5 0 --minutes 4

# terminal 3: the controller
ros2 run bug_algorithms_py bug2 --ros-args -p goal_x:=5.0 -p goal_y:=0.0
#   or your Method R node with the same goal

# terminal 4 (once per world): check the velocity type, then record a bag of the run
ros2 topic type /cmd_vel            # geometry_msgs/msg/TwistStamped on Jazzy
ros2 bag record -o W1-a_bug2_r1 --topics /odom /scan /cmd_vel /ground_truth
```

The monitor stops by itself when the robot reaches the goal or at the time limit, prints
its summary, and writes `c2_lab3_run_<time>.txt` (the summary) and `.csv` (the trace, one
line every 0.2 s) into `labs/submission/c2_lab3/` of the repository. Rename each pair after
the run id (`W1-a_bug2_r1.txt`, `W1-a_bug2_r1.csv`) and keep them in your project folder.
Stop the controller (Ctrl+C) after the monitor has printed its summary. Collect one row per
run in your own table (`runs.csv`): run id, method, success, time, path length, path ratio,
clearance, close calls, bumps.

## 6. Milestones

| # | Week | Milestone | Check |
|---|---|---|---|
| M1 | 1 | Setup and dry run: the bug arena runs; `ros2 topic type /cmd_vel` checked; Bug2 reaches W1-a while the monitor records it | one monitor summary with `reached YES`, one row in `runs.csv` |
| M2 | 2 | Method R: a node `goal_avoider` in your own package that combines `go_to_goal_speeds` with the sector rules of `reactive_nav_py`; it stops on stale scans and on UNKNOWN front sectors | W1-a and W2-c reached; a unit test of the decision function (pure Python, no ROS) |
| M3 | 3 | All 36 runs recorded | complete `runs.csv`, 36 monitor summaries and traces, one bag per (world, method) |
| M4 | 4 | Report and video | the deliverables below |

## 7. Deliverables

1. **Code**: your package (Method R node, its unit tests, a launch file or script that runs
   one run from a run id), in a Git repository you own. It builds with `colcon build` and its
   tests pass with `colcon test`.
2. **Data**: `runs.csv`, all monitor summaries (`.txt`) and traces (`.csv`), and a summary
   table per method and world (success rate, mean time and path ratio of the successful
   runs, smallest clearance, total bumps).
3. **Plots**: for each of W2-a, W2-b, W3-c, the paths of both methods (x, y from the
   traces) on one figure with the obstacles drawn; one plot of clearance against time for
   one run per method.
4. **Report** (at most 4 pages): setup (versions, any coordinate changes), the table, the
   plots, an analysis of each failure (what the robot did, which rule caused it, evidence
   from the trace or bag), and the answer to the question of section 1.
5. **Video** (at most 3 minutes): one run of each method on W3-c with the monitor summary
   visible.
6. **Project report questions**: the quiz under the lesson *Final Project* on the platform.

## 8. Rubric (100 points)

| Criterion | Excellent | Proficient | Developing | Missing |
|---|---|---|---|---|
| **A. Reproducible setup** (10) | 10: one command per run; versions and any coordinate change documented; a reader can repeat a run | 7: runs repeatable with the README, small gaps | 4: runs need guesswork | 0 |
| **B. Method R controller** (20) | 20: goal seeking + sector rules; stops on UNKNOWN and on stale scans (shown); publishes the type `/cmd_vel` carries; unit-tested decision function | 14: works on W1 and W2-c; one safety case untested | 7: drives to goals but ignores UNKNOWN or stale data | 0 |
| **C. Experiment executed** (15) | 15: all 36 runs, restarted from the origin, monitor before controller, bags present | 10: ≥ 30 runs, protocol followed | 5: < 30 runs or protocol broken (e.g. no restart) | 0 |
| **D. Data and metrics** (15) | 15: complete CSVs, summary table, all required plots, units and frames correct | 10: table and most plots | 5: table only | 0 |
| **E. Analysis** (30) | 30: every failure explained with evidence (trace/bag/log line) and tied to a rule of the method; differences in time, path ratio and clearance explained; limitations of the clearance proxy and of odometry stated | 21: correct comparison, most failures explained | 12: numbers reported with little explanation | 0 |
| **F. Report and video** (10) | 10: clear, ≤ 4 pages, figures readable, video shows both methods and the summary | 7: minor clarity issues | 4: hard to follow or video missing | 0 |

Pass mark for the project: 60 points. The platform's report questions are graded
separately (pass mark 60%, two attempts).

## 9. Known limits (state them in your report if they affect you)

- The clearance is measured from the laser, not the robot body (the Burger's body ends about
  0.10 m from its center); a reading below `range_min` (0.12 m) is invalid and is not
  counted. Use the bump count and the Gazebo window too.
- The monitor judges arrival with `/ground_truth`, which only a simulator gives. Your nodes
  use `/odom`, which drifts (lesson *Encoders and Odometry*): small here, larger on a real robot.
- The repository's Bug2 stops with `UNREACHABLE` after one lap with no leave point; a
  reactive node has no such rule, so on W1-b the time limit ends its run.
