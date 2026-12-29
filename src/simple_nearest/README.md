# simple_nearest

The code of the live coding video "Find the Nearest Object with the Laser" (course 2, unit Laser Scanners).
The TurtleBot3 looks for the nearest object, and a red ball shows it in RViz.

```bash
ros2 launch turtlebot3_gazebo turtlebot3_world.launch.py     # terminal 1
rviz2                                                        # terminal 2: add /scan and /nearest
ros2 run simple_nearest nearest                              # terminal 3
```

| Function | What it does |
|---|---|
| `nearest_beam(scan)` | the number of the shortest beam; values that are not distances are skipped |
| `beam_angle(scan, i)` | the direction of beam i |
| `to_point(angle, distance)` | a direction and a distance become x and y |
| `Nearest` | does the three steps for each scan, and sends the red ball |

The point is measured from the laser, so the ball uses the header of the scan. With the frame `odom`, the ball is
right only as long as the robot does not move.
