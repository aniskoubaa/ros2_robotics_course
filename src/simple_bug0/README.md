# simple_bug0: Bug0 with small functions

The code of the live coding video "Write Bug0" (course 2, unit Bug Algorithms). A TurtleBot3 goes to
a goal behind an obstacle. It has no map: it uses its laser and its odometry.

```bash
ros2 launch course_worlds tb3_world.launch.py world:=box_arena    # terminal 1
ros2 run simple_bug0 bug0                                         # terminal 2: goal (3, 0)
```

Then the cup, where Bug0 drives in a loop:

```bash
ros2 launch course_worlds tb3_world.launch.py world:=bug_arena
ros2 run simple_bug0 bug0 --ros-args -p goal_x:=5.0
```

Start the world again before each run, so that the odometry starts at zero.

## Three files, one job each

| File | Function | Job |
|---|---|---|
| `measure.py` | `to_goal(pose, goal)` | the distance to the goal, and its angle in degrees |
| `measure.py` | `nearest(scan, direction, width)` | the nearest distance around one direction; used 3 times: front, right, toward the goal |
| `behaviors.py` | `go_to_goal(angle)` | the speeds of the first behavior |
| `behaviors.py` | `follow_wall(front, right)` | the speeds of the second behavior, wall on the right side |
| `behaviors.py` | `switch(state, distance, view)` | the next state: `GO`, `FOLLOW` or `DONE` |
| `bug0.py` | `move(forward, turn)` | sends the velocity |

When a sector has no good distance, `nearest` returns 0.0. This counts as near, so the robot does not
drive to a place that it cannot see.

One view, toward the goal, decides both changes: below 0.50 m the robot starts to follow the wall, and
above 2.00 m (or up to the goal) it leaves. Two different distances, so the robot does not switch all
the time between the two behaviors.

## Test without a robot

```bash
python3 src/ros2_robotics_course/src/simple_bug0/try_switch.py    # FOLLOW, FOLLOW, GO, DONE
colcon test --packages-select simple_bug0
```

## Practice

1. Change `FREE` from 2.0 to 3.0, and run the cup again. What changes? Then think of a deeper cup.
2. Add the function `check_laser` of `simple_avoider`: no scan for half a second means stop.

`bug_algorithms_py` is the complete version, with Bug0, Bug1 and Bug2.
