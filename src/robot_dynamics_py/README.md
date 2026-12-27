# robot_dynamics_py

Course 2, unit *Robot Dynamics*: a small model of a wheeled robot, in plain Python, and a ROS 2 node
that moves it.

| File / executable | What it does |
|---|---|
| `straight_robot.py` | the model of a robot that drives straight: force, friction, acceleration, speed, position |
| `diff_drive_robot.py` | the same model with two wheels, so the robot can also turn |
| `run_model` | runs the straight model with a constant force, and prints a table |
| `robot_sim` | the node: `/cmd_vel` (`TwistStamped`) in; `/odom` and the transform `odom` to `base_link` out |

The robot has a mass of 20 kg and an inertia of 1.2 kg m². Each wheel pushes with 5 N at most, 0.24 m
from the center. The friction is 10 N for each m/s, so the top speed is 1 m/s.

## Run the model

```bash
ros2 run robot_dynamics_py run_model
ros2 run robot_dynamics_py run_model --mass 40        # a loaded robot
ros2 run robot_dynamics_py run_model --dt 5 --seconds 20 --every 5    # a too large time step
```

## Run the node

```bash
ros2 run robot_dynamics_py robot_sim
ros2 topic pub -r 10 /cmd_vel geometry_msgs/msg/TwistStamped "{twist: {linear: {x: 0.5}}}"
ros2 topic echo /odom --field twist.twist.linear.x
```

Parameters: `mass`, `inertia`, `friction`, `max_wheel_force`. For example `--ros-args -p mass:=40.0`.

The model is simple: the friction only grows with the speed, the wheels never slip, and the motors
answer immediately.
