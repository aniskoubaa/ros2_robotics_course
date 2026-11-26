# nav2_goals_py — map a world with SLAM, then navigate it with Nav2

Course 3, modules 5 and 6 (lessons 5a–6d). TurtleBot3 burger in the TurtleBot3 world,
ROS 2 Jazzy, Gazebo Harmonic, Cartographer, Nav2.

| Executable / launch | What it teaches | Lesson |
|---|---|---|
| `launch/tb3_world.launch.py` (`gui:=false`) | the TurtleBot3 world; same as `turtlebot3_world.launch.py`, with a switch for the Gazebo window | 5b |
| `launch/mapping.launch.py` (`rviz:=false`) | Cartographer SLAM (`turtlebot3_cartographer`), smaller RViz | 5b |
| `mapping_tour` | drives a fixed route on `/odom` (turn toward a point, drive, correct the heading), so a mapping run can be repeated | 5b |
| `launch/navigation.launch.py` (`map:=`, `rviz:=`, `bt:=`) | Nav2 bringup with the TurtleBot3 parameters; `bt:=` swaps the behavior tree | 5b, 6a–6d, 8 |
| `set_initial_pose` | the 2D Pose Estimate in code: `/initialpose`, then AMCL's answer on `/amcl_pose` | 5b, 6d |
| `go_to_goal x y yaw` | one `NavigateToPose` goal: feedback once per second, result, cancel on Ctrl-C | 5b, 6b |
| `waypoints` | a mission of three poses with the Simple Commander (`BasicNavigator.followWaypoints`) | 6d |
| `nav_metrics` | listens to the action status/feedback and `/odom`; one CSV line per goal: result, time, distance, recoveries | 6b, project |
| `maps/tb3_world.yaml` | the map made by `mapping_tour` + Cartographer (below) | 5a |

**The map frame.** SLAM starts the map where the robot started, so (0, 0) of
`maps/tb3_world.yaml` is the spawn point (Gazebo x = -2.0, y = -0.5) and x points the way the
robot faced. A student who maps from the same spawn point gets the same frame, so the goals of
this package and of lab `c3_lab2` work on the student's own map too.

## Measured on the course machine (2026-11-03, Jazzy, headless Gazebo)

- `mapping_tour` + Cartographer: 125 s, map 124 × 115 cells at 0.05 m, outer wall closed,
  nine round pillars.
- `go_to_goal` to the three lab goals: SUCCEEDED in 7.4 s, 26.3 s and 18.4 s (1.21 m, 1.98 m,
  1.65 m driven). Another run: 4.7 s, 13.0 s, 22.0 s.
- `waypoints`: mission SUCCEEDED (6.0 s, 9.6 s, 14.5 s per waypoint in one run).
- Ctrl-C on `go_to_goal`: the goal is canceled and the robot stops (`linear.x` 0.0).
- `mapping_tour` killed by `timeout` before the SIGTERM handler existed: the robot **kept
  driving** at its last speed (the Gazebo diff-drive has no command timeout). Every node that
  drives therefore sends a zero command on Ctrl-C and on SIGTERM.

## Two facts that cost time

1. **Give the initial pose within about 60 s after starting Nav2.** The global costmap waits
   for the `map → odom` transform, which AMCL publishes only after an initial pose. Without it,
   `planner_server` fails to activate after 60 s, the lifecycle manager prints
   `Failed to bring up all requested nodes. Aborting bringup.`, and `bt_navigator` stays
   `inactive` for good (reproduced 2026-11-03). Restart Nav2 and give the pose sooner.
2. **Goals are rejected until `bt_navigator` is active.** `go_to_goal` asks
   `/bt_navigator/get_state` once per second before sending (like `waitUntilNav2Active`).

`waypoints` sets the initial pose to (0, 0, 0) itself: run it with the robot at its start pose.
