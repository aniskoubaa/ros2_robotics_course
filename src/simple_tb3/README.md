# simple_tb3

The code of the live coding video "Your First TurtleBot3 Node" (course 2, unit TurtleBot3 Simulation).
The TurtleBot3 drives one meter, and it stops.

```bash
export TURTLEBOT3_MODEL=burger
ros2 launch turtlebot3_gazebo empty_world.launch.py      # terminal 1: the robot in an empty world
ros2 run simple_tb3 drive                                # terminal 2: one meter, then stop
```

| Function | What it does |
|---|---|
| `send_speed(speed)` | sends one forward speed, in meters per second |
| `distance_driven(start)` | the distance from the start, from the odometry |
| `drive(meters)` | drives forward, and sends zero after this distance |

The robot does not move, and there is no error? Check the message type: `ros2 topic info /cmd_vel`.
The TurtleBot3 on ROS 2 Jazzy listens to `TwistStamped`, not to `Twist`.

Try it: after one meter, drive back to the start line. Which speed do you need?
