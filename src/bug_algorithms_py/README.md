# bug_algorithms_py: Bug0, Bug1 and Bug2 on TurtleBot3 (course 2, module "Bug Algorithms")

A TurtleBot3 must reach a goal G with no map. It only knows where G is, where it is (`/odom`),
and what its laser sees. The module "Bug Algorithms" explains the three algorithms; this package runs them.

```bash
ros2 launch course_worlds bug_world.launch.py rviz:=true                      # terminal 1
ros2 run bug_algorithms_py bug2 --ros-args -p goal_x:=5.0 -p goal_y:=0.0      # terminal 2
```

`bug0` and `bug1` take the same parameters. The goal is in the `odom` frame (the course worlds
spawn the robot at the world origin, so it is also the world frame).

## Files

| File | What it does |
|---|---|
| `bug_common.py` | What the three share: the numbers (HIT_DIST 0.45 m, WALL_DIST 0.35 m, …), `go_to_goal()` (the P-controller of lesson "Go to Goal"), `follow_wall()` (the obstacle on the right), `dist_to_mline()`, `goal_cone()`. |
| `bug0_logic.py` | **Bug0**: leave the wall when the cone toward G is free for 2 m (or up to G). No memory. |
| `bug1_logic.py` | **Bug1**: go once round the obstacle, remember Q (the point closest to G), go back to Q the shorter way (turning round and following with the wall on the left when that is shorter), leave there. Blocked again at Q: UNREACHABLE. |
| `bug2_logic.py` | **Bug2**: leave on the m-line (S–G) at a point closer to G than H by 0.10 m. Back at H with no leave point: UNREACHABLE. |
| `bug_node.py` | One thin node for the three (`bug0`, `bug1`, `bug2` executables): `/odom` and `/scan` in, `/cmd_vel` out (TwistStamped on Jazzy), watchdogs on both inputs (0.5 s), zero velocity on Ctrl+C. It also publishes `/bug_markers` for RViz: the m-line (blue), G (yellow), every H (red), every L (green) and the path (black). |

The sensing rules are those of the obstacle avoider (`reactive_nav_py`, lesson "Obstacle Avoidance on TurtleBot3"): a sector
with too few valid or no-return beams is UNKNOWN, and an UNKNOWN front or wall side stops the
robot.

## Measured in Gazebo (the cup)

Measured on ROS 2 Jazzy + Gazebo Harmonic (headless, real time), world `bug_arena`, one run
each (Bug0 and Bug2: 2026-11-03; Bug1 re-run 2026-12-15 after the fix that makes it go back to Q
the shorter way), by the monitor `course_labs c2_lab3_monitor` (ground truth: where Gazebo says the robot
really is). Clearance = the smallest laser reading of the run (from the laser at the robot
center; the Burger's body ends about 0.10 m from it).

| Algorithm | Goal | Result | Time | True path | Clearance | Events (from the node's log) |
|---|---|---|---|---|---|---|
| Bug0 | (5, 0) behind the cup | **never reached** (stopped after 240 s, 4.0 m from G) | — | 23.3 m in 240 s | 0.267 m | H (2.58, 0.00) at 18 s, L (0.97, 0.54) at the opening at 42 s, H again at 59 s, … one loop every ~40 s |
| Bug1 | (5, 0) | reached | 291 s | 30.7 m | 0.131 m | H (2.58, 0.00) at 20 s, lap of 18.2 m at 193 s, Q (3.94, −0.23), going back (turned round), L = Q (3.84, −0.40) at 280 s |
| Bug2 | (5, 0) | reached | 119 s | 12.8 m | 0.196 m | H (2.58, 0.00) at 18 s, L (3.86, 0.06) at 106 s |
| Bug2 | (0, 3.2) in the closed room | **UNREACHABLE** after 101 s | — | 10.5 m (in 6 min, stopped at H) | 0.260 m | H (−0.02, 2.20), back at H, no leave point |
| Bug1 | (0, 3.2) in the closed room | **UNREACHABLE** after 125 s | — | 12.7 m (in 8 min, stopped at Q) | 0.269 m | H (−0.02, 2.20) at 21 s, lap 8.2 m at 102 s, Q (−0.87, 3.31), going on, L = Q at 123 s, blocked again at Q |

No bumps (told to drive but not moving) in any run.

![true paths of the three Bugs around the cup](doc/cup_runs.png)

![Bug1 and Bug2 with the goal in the closed room](doc/room_runs.png)

**Limits, kept on purpose (lesson "Run Bug2 on TurtleBot3"):** the smallest clearances (Bug1 0.13 m, Bug2 0.20 m) are
where the robot rounds the thin end of a cup arm: the P-controller turns hard toward the wall
it is losing. It never touched the wall in these runs, but a real robot with a wider body or a
slower laser needs a larger `WALL_DIST`. The Bugs trust `/odom`: restart the world (or the
robot) before each run so that `/odom` starts at S.

## Tests

`colcon test --packages-select bug_algorithms_py`: the Bug2 transitions on scripted
inputs; whole runs of all three Bugs in a small 2D world (`test/mini_world.py`: a kinematic
robot with a ray-cast 360-beam laser) on the cup, a box, a thin pillar and a closed box; and
the real node on a ROS 2 graph (no odometry → stop, blind laser → stop, odometry lost → stop
within 0.5 s, at G → stop).
