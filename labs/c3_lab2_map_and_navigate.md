# Course 3, Lab 2: map a world, then navigate it with Nav2

**Goal:** you build a map of the TurtleBot3 world with SLAM, save it, start Nav2 with
your map, and send the robot to three goals from your own program. A monitor measures
every goal: result, time, distance and recoveries.

**Lessons it applies:** 5a (occupancy grid, cells and metres), 5b (SLAM, map saver, initial
pose, Nav2 goal), 6b (actions: goal, feedback, result), 6d (state estimation with AMCL).

**You will write:** five small functions (TODO 1–5) in
`src/course_labs/course_labs/c3_lab2_navigate.py`. The ROS node at the bottom of the file
is given: read it, but you do not need to change it.
**You will submit:** `labs/submission/c3_lab2/REPORT.md` and your monitor result
(`c3_lab2_run_<time>.txt`).

**Time:** about 2 hours. **Prerequisites:** the course installed (`./course doctor` says
ALL GOOD), lab 1 of this course, and lessons 5a–6d.

---

## Before you start

```bash
cd ~/ros2_ws/src/ros2_robotics_course
./course check c3_lab2          # all checks fail: the TODOs are empty
```

Every terminal below needs the course environment. `install.sh` already added it to
`~/.bashrc`; in a terminal opened before the installation, run `source ~/.bashrc`.

## Part A: build the map (30 min)

Three terminals, exactly as in lesson 5b:

```bash
# T1: the world (Gazebo opens; the robot stands at Gazebo x=-2.0, y=-0.5)
ros2 launch turtlebot3_gazebo turtlebot3_world.launch.py
# T2: SLAM (RViz opens and shows the map growing)
ros2 launch turtlebot3_cartographer cartographer.launch.py use_sim_time:=True
# T3: drive around the pillars, slowly
ros2 run turtlebot3_teleop teleop_keyboard
```

Drive slowly (two or three presses of `w`, never more than 0.15 m/s) and turn on the spot
from time to time, so the laser sees every wall from more than one place. The map is good
when the outer wall is closed and all nine pillars are round.

> **No time to drive?** Stop teleop and run the same route as the course demo instead:
> `ros2 run nav2_goals_py mapping_tour --ros-args -p use_sim_time:=true` (about 2 minutes).

Save the map **while SLAM still runs**, then stop T2 and T3 (Ctrl-C). Keep T1.

```bash
# T4
ros2 run nav2_map_server map_saver_cli -f ~/map
ls ~/map.*                       # map.pgm (the picture) and map.yaml (its description)
cat ~/map.yaml
```

Expected: `Map saved successfully`. If it says `Failed to spin map subscription`, SLAM
was already stopped: start T2 again (the map is lost) or wait a few seconds and retry.

**Look at `origin` in `map.yaml`.** SLAM starts the map where the robot started: the
robot's start pose is (0, 0) of your map, and x points the way the robot faced. Gazebo
(-2.0, -0.5) is (0, 0) here. Write this in your report (A4).

## Part B: check goals on the map (30 min, no robot needed)

Open `c3_lab2_navigate.py`. The goals are in the frame of your map:

| Goal | x (m) | y (m) | yaw (rad) | where |
|---|---|---|---|---|
| 1 | 1.45 | -0.05 | 0.0 | between the first four pillars |
| 2 | 2.55 | 1.05 | 1.57 | between the middle pillars, facing up |
| 3 | 3.70 | 0.50 | 0.0 | right of the pillars |

Before sending a goal, the program checks that it lies on a **free** cell of the map. A
goal in a wall or in unknown space can never succeed.

- **TODO 1 `world_to_cell`:** metres → cell. `col = floor((x - origin_x) / resolution)`,
  the same for the row. Use `math.floor`: `int(-0.2)` is 0, but the point is outside the map.
- **TODO 2 `is_free`:** outside the map → False; the value is `data[row * width + col]`;
  free means `0 <= value < 50` (unknown is `-1`).
- **TODO 3 `yaw_to_quaternion`:** `z = sin(yaw/2)`, `w = cos(yaw/2)`.
- **TODO 4 `result_name`:** the status number of the action result → its name.
- **TODO 5 `summarize`:** the success rate and the mean time of the successful goals.

```bash
./course check c3_lab2          # repeat until every check passes
```

## Part C: navigate (40 min)

Keep T1 (Gazebo). If the robot moved during mapping, restart T1 so it stands at its start.

```bash
# T2: Nav2 with YOUR map (RViz opens)
ros2 launch turtlebot3_navigation2 navigation2.launch.py use_sim_time:=True map:=$HOME/map.yaml
# T3: the monitor; it waits for 3 goals
cd ~/ros2_ws/src/ros2_robotics_course/labs/submission/c3_lab2
ros2 run course_labs c3_lab2_monitor
# T4: your program; start it within one minute after T2 (see Troubleshooting)
ros2 run course_labs c3_lab2_navigate
```

What you should see:

1. T4 prints `Initial pose: x=0.0 y=0.0 yaw=0.0`. In RViz the robot jumps to its place and
   the green laser points lie **on** the black walls of the map. This is the 2D Pose
   Estimate of lesson 5b, done in code.
2. For each goal: `Goal 1: x=1.45 y=-0.05 yaw=0.0 (cell (...), free)`, then the planned
   path appears in RViz, the robot drives, and `Goal 1: SUCCEEDED in ... s`.
3. At the end, T4 prints the summary and saves `c3_lab2_results.csv`; T3 prints its own
   table and `LAB 2 COMPLETE`.

In the course runs (Jazzy, the map of `mapping_tour`), the three goals took 7.4 s,
26.3 s and 18.4 s. Your times will differ a little.

**Completion criterion:** the monitor prints `LAB 2 COMPLETE`: three goals, all SUCCEEDED,
each in less than 60 s.

Then try two experiments for your report: B3 (a goal inside a pillar) and C3 (comment out
the `set_initial_pose` call, rebuild nothing, restart Nav2 and run again).

## Troubleshooting

| You see | Cause and fix |
|---|---|
| `No /map: is Nav2 running with your map?` | T2 is not running, or `map:=` points to a wrong file. Check `ls ~/map.yaml`. |
| `AMCL did not answer` | Nav2 is not running, or it is still loading. Start T2 first, then T4 within one minute. |
| T2 prints `Failed to change state for node: planner_server` and `Aborting bringup` | Nobody gave the initial pose within about 60 s after Nav2 started: the costmaps wait for the robot's pose, and the lifecycle manager gives up. Restart T2 and run T4 (or click 2D Pose Estimate) within one minute. |
| The laser points do not lie on the walls | The robot is not at its start pose. Restart T1 (Gazebo) and T2 (Nav2). |
| `Goal ... not free, skipped` for every goal | TODO 1 or TODO 2 is wrong (run `./course check c3_lab2`), or your map has a different origin: did the robot start at the spawn point when you mapped? |
| A goal ABORTED after recoveries | The goal is too close to a pillar for the inflated costmap. Move it 0.2 m away. |
| The robot drives, stops, drives | `teleop_keyboard` is still running and sends zero speeds. Stop it (report D1). |
| `Failed to spin map subscription` | map_saver started after SLAM stopped, or the network is slow: retry with `--ros-args -p save_map_timeout:=10.0`. |

## Submit

Fill `labs/submission/c3_lab2/REPORT.md`, put your `c3_lab2_run_<time>.txt` in the same
folder, then `./course submit c3_lab2 <your ID>`.
