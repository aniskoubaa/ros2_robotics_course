# simple_bug1: Bug1, which is Bug0 with a memory

The code of the live coding video "Write Bug1" (course 2, unit Bug Algorithms). It uses the functions of
[`simple_bug0`](../simple_bug0) without a change, and adds the memory of one lap.

```bash
ros2 launch course_worlds tb3_world.launch.py world:=box_arena    # terminal 1
ros2 run simple_bug1 bug1                                         # terminal 2: goal (3, 0)
```

Then the cup, where Bug0 drives in a loop, and a closed room, where no robot can reach the goal:

```bash
ros2 launch course_worlds tb3_world.launch.py world:=bug_arena
ros2 run simple_bug1 bug1 --ros-args -p goal_x:=5.0                  # the cup: DONE
ros2 run simple_bug1 bug1 --ros-args -p goal_x:=0.0 -p goal_y:=3.2   # the closed room: NO WAY
```

Start the world again before each run, so that the odometry starts at zero.

## What is new

| File | Function | Job |
|---|---|---|
| `behaviors.py` | `follow_side(front, wall, side)` | `follow_wall` of Bug0, for a wall on the `RIGHT` or on the `LEFT` side |
| `behaviors.py` | `switch(state, distance, view, wall, lap)` | the next state |
| `memory.py` | `Lap(hit, distance)` | starts a lap at the hit point |
| `memory.py` | `update(here, distance)` | adds the driven meters, and remembers the best point Q |
| `memory.py` | `complete()`, `at_best()` | back at the hit point? at Q? |
| `memory.py` | `shorter_side()` | the side of the wall for the shorter way to Q |

| State | What the robot does | Until |
|---|---|---|
| `GO` | drives to the goal | an obstacle is nearer than 0.50 m |
| `LAP` | makes one full lap, wall on the right | it is back at the hit point |
| `TURN` | turns on the spot | the wall is near, on the shorter side |
| `TO Q` | follows the wall | it is at the best point, Q |
| `DONE` | stops | the end |
| `NO WAY` | stops: at Q, the wall still blocks the way | the end |

## Test without a robot

```bash
python3 src/ros2_robotics_course/src/simple_bug1/try_switch.py
colcon test --packages-select simple_bug1
```

## Practice

1. After the lap, use always the right side. Compare the time in the cup.
2. Change `CLOSE` from 0.30 to 0.05. Does the lap still end? Why?

`bug_algorithms_py` is the complete version, with Bug0, Bug1 and Bug2.
