# simple_avoider: obstacle avoidance with small functions

The code of the live coding video "Write an Obstacle Avoider" (course 2, unit Reactive Obstacle
Avoidance). A TurtleBot3 drives alone between the pillars. It uses only its laser.

```bash
export TURTLEBOT3_MODEL=burger
ros2 launch turtlebot3_gazebo turtlebot3_world.launch.py     # terminal 1
ros2 run simple_avoider avoider                              # terminal 2, Ctrl+C stops the robot
```

## Three files, one job each

| File | Function | Job | Used |
|---|---|---|---|
| `scan_tools.py` | `nearest(scan, first, last)` | the nearest distance between two angles, in degrees | 3 times: front, left, right |
| `decision.py` | `more_room(left, right)` | the side with more room | in `decide` |
| `decision.py` | `decide(state, front, left, right)` | the next state: `DRIVE`, `LEFT`, `RIGHT` or `STOP` | for each scan |
| `avoider.py` | `move(state)` | prints a new state and sends its velocity | 3 times: each scan, silent laser, Ctrl+C |

The rule: turn below 0.50 m, drive again from 0.70 m, keep the state between them. When a sector has
no good distance, `nearest` returns 0.0, and the robot stops.

## Test without a robot

```bash
python3 src/ros2_robotics_course/src/simple_avoider/try_decision.py    # DRIVE, LEFT, LEFT, DRIVE
colcon test --packages-select simple_avoider
```

## Practice

1. Change the front sector from 20 to 30 degrees on each side. Does the robot stay farther from the pillars?
2. Change the speeds in the table `SPEEDS`.

`reactive_nav_py` is the complete version: it also asks for enough good beams in each sector.
