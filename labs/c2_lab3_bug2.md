# Course 2, Lab 3: Bug2 around the cup

**Goal:** your program drives a TurtleBot3 from S = (0, 0) to G = (5, 0), around a cup-shaped
obstacle that stands in the way, with the Bug2 algorithm. Then it proves that it can also give
up: when the goal is inside a closed room, it goes once round the room and stops with
`UNREACHABLE`.

**Lessons it applies:** 8a (Bug0, Bug1 and the leave rule), 8b (Bug2 and the m-line), 8c (the
Bug2 node: states and sensing), 8d (running Bug2 on TurtleBot3, the unreachable goal).

**You will write:** four small functions (TODO 1–4) in
`src/course_labs/course_labs/c2_lab3_bug2.py`.
**You will submit:** `labs/submission/c2_lab3/REPORT.md` and your monitor results.

| Part | What | Time |
|---|---|---|
| A | TODO 1–4, checked without the simulator | 40 min |
| B | Run your Bug2 around the cup | 30 min |
| C | Compare with Bug0 and Bug1, and the closed room | 35 min |
| D | Questions | 15 min |

## Before you start

- Lab 2 is done: you know sectors, UNKNOWN and the scan watchdog.
- The course repository is built in `~/ros2_ws` and sourced in every terminal.

The world (`ros2 launch course_worlds bug_world.launch.py`):

![the bug arena: the orange cup between S and G, the purple closed room above](images/c2_bug_arena.png)

| Thing | Where (metres, odom frame = world frame) |
|---|---|
| Start S (blue pad) | (0, 0), facing +x |
| Goal G (yellow pad) | (5, 0), behind the cup |
| The cup (orange) | x 1.0 … 3.5, y −1.5 … 1.5, walls 0.5 m thick, open toward S |
| The closed room (purple) | 1.2 m × 1.2 m around (0, 3.2); a goal inside it cannot be reached |

## Bug2 in four functions

```
GO_TO_GOAL   turn toward G, drive when roughly aimed (lesson 1f)           written for you
             front closer than HIT_DIST (0.45 m) -> remember H, FOLLOW_WALL
FOLLOW_WALL  keep the obstacle on the RIGHT at WALL_DIST (0.35 m)          TODO 2
             leave when: armed, on the m-line, closer to G than H by 0.10   TODO 1 and 3
             back at H with no leave point -> UNREACHABLE                   TODO 4
```

"Armed" means: the robot has been more than 0.5 m away from H. Without it, the robot would
"leave" or "give up" right at H, where it is still standing.

## Part A: the four functions (40 min)

**TODO 1 `dist_to_mline(start, goal, p)`**: the distance from p to the SEGMENT S–G (project p
on the line, keep the projection between S and G).

**TODO 2 `follow_wall(front_nearest, right_nearest)`**: wall ahead → turn left on the spot;
wall lost → arc right; otherwise a P-controller on the right distance.

**TODO 3 `should_leave(armed, line_dist, d, hit_dist)`**: the Bug2 leave rule.

**TODO 4 `is_back_at_hit(armed, from_hit)`**: the give-up test.

```bash
cd ~/ros2_ws/src/ros2_robotics_course
./course check c2_lab3
```

The last two checks drive your whole Bug2 in a small 2D simulation of the cup and of a closed
box: they pass only when all four TODOs are right.

## Part B: around the cup (30 min)

```bash
./course sim bug                                  # terminal 1: Gazebo with the arena
./course monitor c2_lab3                          # terminal 2: start it FIRST (goal 5, 0)
ros2 run course_labs c2_lab3_bug2 --ros-args -p goal_x:=5.0 -p goal_y:=0.0    # terminal 3
```

**What you should see:** the robot drives straight into the cup and stops 0.45 m before its back
wall: `HIT at (2.58, 0.00)`. It turns left and follows the wall with the wall on its right: up
the back wall, out along the upper arm, round the end of the arm, back along the outside, and
down the outer back wall. Where it crosses the m-line again (y = 0, behind the cup) it prints
`LEAVE` and drives to G. The monitor stops when the robot is really within 0.20 m of G.

Reference run (the lab's reference solution, ROS 2 Jazzy, Gazebo Harmonic):
`HIT at (2.58, 0.00), 2.42 m from G`, `LEAVE at (3.83, 0.08), 1.17 m from G`; the monitor says
`reached YES after 119.8 s`, true path 12.88 m, clearance 0.269 m, 0 bumps.

To see the m-line, H and L: run the course's Bug2 once with RViz
(`ros2 launch course_worlds bug_world.launch.py rviz:=true` and
`ros2 run bug_algorithms_py bug2`): it publishes them on `/bug_markers`.

## Part C: compare (35 min)

Restart the world before each run (Ctrl+C in terminal 1, then `./course sim bug` again), so the
robot starts at S and `/odom` starts at zero.

| Run | Program | Goal | Monitor |
|---|---|---|---|
| C1 | `ros2 run bug_algorithms_py bug0 --ros-args -p goal_x:=5.0 -p goal_y:=0.0` | (5, 0) | `./course monitor c2_lab3 --minutes 4` |
| C2 | `ros2 run bug_algorithms_py bug1 --ros-args -p goal_x:=5.0 -p goal_y:=0.0` | (5, 0) | `./course monitor c2_lab3 --minutes 8` |
| C3 | your `c2_lab3_bug2 --ros-args -p goal_x:=0.0 -p goal_y:=3.2` | in the room | `./course monitor c2_lab3 --goal 0 3.2` |

**Predict before you run:** C1 (Bug0): where does it leave the wall, and what happens next?
C2 (Bug1): is its path longer or shorter than your Bug2's, and why? C3: where does your Bug2
stop, and what does it print?

Reference runs (one each, same stack):

| Run | Result | Time | True path |
|---|---|---|---|
| C1 Bug0 | never reached: it leaves the wall at the opening of the cup (L ≈ (0.97, 0.54)), drives back in, and repeats about every 40 s | stopped at 240 s | 23.3 m |
| C2 Bug1 | reached; one full lap of 18.3 m first | 295 s | 31.5 m |
| C3 Bug2, goal in the room | `UNREACHABLE: back at H, no leave point`, at about 100 s; the robot stays at H = (−0.02, 2.20) | — | 10.5 m |

## Troubleshooting

| Problem | Cause and fix |
|---|---|
| `NotImplementedError: TODO n` | A TODO is still empty. Run `./course check c2_lab3`. |
| The robot never leaves the wall | TODO 3: the m-line test uses the wrong distance (TODO 1 must be a SEGMENT), or `MLINE_TOL` is too small for your speed. |
| It leaves at once, right after the hit | TODO 3 or 4 ignores `armed`. |
| It follows the wall too close and scrapes it | TODO 2: the sign of omega. Too close on the right must give omega > 0 (turn left). |
| `UNREACHABLE` around the cup | TODO 3 never fires on the far side: print `line_dist` and `d` while it follows the wall. |
| The robot drives off the goal, or the goal is wrong | The world was not restarted: `/odom` did not start at (0, 0). |

## Completion criterion

`./course check c2_lab3` passes every check; run B reaches the goal (monitor: `reached YES`, 0
bumps); run C3 ends with `UNREACHABLE` and the robot stopped. Fill in
`labs/submission/c2_lab3/REPORT.md`.
