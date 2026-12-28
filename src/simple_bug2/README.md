# simple_bug2: Bug2, which is Bug0 with a line and a hit point

The code of the live coding video "Write Bug2" (course 2, unit Bug Algorithms). It uses the functions of
[`simple_bug0`](../simple_bug0) without a change, and adds the line from the start to the goal and one hit point.

```bash
ros2 launch course_worlds tb3_world.launch.py world:=box_arena    # terminal 1
ros2 run simple_bug2 bug2                                         # terminal 2: goal (3, 0)
```

Then the cup, the cup from a higher start, and a closed room, where no robot can reach the goal:

```bash
ros2 launch course_worlds tb3_world.launch.py world:=bug_arena
ros2 run simple_bug2 bug2 --ros-args -p goal_x:=5.0                    # the cup: DONE
ros2 run simple_bug2 bug2 --ros-args -p goal_x:=0.0 -p goal_y:=3.2     # the closed room: NO WAY

ros2 launch course_worlds tb3_world.launch.py world:=bug_arena y:=0.75
ros2 run simple_bug2 bug2 --ros-args -p goal_x:=5.0 -p goal_y:=-0.75   # crosses the line inside the cup: DONE
```

Start the world again before each run, so that the odometry starts at zero.

## What is new

| File | Function | Job |
|---|---|---|
| `line.py` | `from_line(start, goal, here)` | the distance from the robot to the line: area / base |
| `line.py` | `can_leave(line, distance, hit)` | on the line again, and closer to the goal than the hit point? |
| `memory.py` | `Hit(point, distance)` | remembers the hit point, and its distance to the goal |
| `memory.py` | `update(here)`, `back()` | was the robot away from the hit point, and is it back? |
| `behaviors.py` | `switch(state, distance, view, line, hit)` | the next state |

| State | What the robot does | Until |
|---|---|---|
| `GO` | drives to the goal | an obstacle is nearer than 0.50 m |
| `FOLLOW` | follows the wall, wall on the right | it can leave (`GO`), or it is back at the hit point (`NO WAY`) |
| `DONE` | stops | the end |
| `NO WAY` | stops: a full lap, and no point to leave | the end |

## Test without a robot

```bash
python3 src/ros2_robotics_course/src/simple_bug2/try_switch.py
colcon test --packages-select simple_bug2
```

## Practice

1. In `can_leave`, remove the condition `closer`. Start at `y:=0.75` in `bug_arena`. What happens in the cup?
2. Change `ON_LINE` from 0.08 to 0.01, and run it a few times. The robot drives about 2.4 cm between two scans.
   Does it always find the line?

`bug_algorithms_py` is the complete version, with Bug0, Bug1 and Bug2.
