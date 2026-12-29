# simple_gyro

The code of the live coding video "Turn the Robot with the IMU" (course 2, unit Sensors and State Estimation).
The TurtleBot3 turns 90 degrees. The angle comes only from the gyroscope: the turn rate times the time, step by step.

```bash
export TURTLEBOT3_MODEL=burger
ros2 launch turtlebot3_gazebo turtlebot3_world.launch.py     # terminal 1
ros2 run simple_gyro turn                                    # terminal 2
```

| Function | What it does |
|---|---|
| `turn_rate()` | waits for a new IMU message, and returns the turn rate in degrees per second |
| `send(speed)`, `stop()` | send one turn speed, or zero |
| `add_step()` | adds one small step to the angle: the turn rate times the time since the last message |
| `turn(degrees)` | turns left until the angle is complete, and prints the angle of the IMU and of the odometry |
| `measure_offset()` | stands still, and takes the mean of 400 turn rates |

A real gyroscope does not read exactly zero at rest. The gyroscope in Gazebo has almost no error, so `REST_ERROR` adds
one on purpose: 3 degrees per second. Without `measure_offset()`, the robot stops after about 77 degrees and not 90.
Set `REST_ERROR = 0.0` to use the sensor of the simulation as it is.

Try it: turn 180 degrees, with and without `measure_offset()`. How big is the error now?
