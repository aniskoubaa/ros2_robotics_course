# robot_dynamics_py

Course 2, unit *Robot Dynamics*: a small model of a wheeled robot, in plain Python, and a ROS 2 node
that moves it.

| File / executable | What it does |
|---|---|
| `straight_robot.py` | the model of a robot that drives straight: force, friction, acceleration, speed, position |
| `diff_drive_robot.py` | the same model with two wheels, so the robot can also turn |
| `run_model` | runs the straight model with a constant force, and prints a table |
| `open_loop` | computes the force from the model, and sends it to a robot with another mass or friction |
| `closed_loop` | the same force, plus feedback: measures the speed and corrects the force |
| `robot_sim` | the node: `/cmd_vel` (`TwistStamped`) in; `/odom` and the transform `odom` to `base_link` out |

The robot has a mass of 20 kg and an inertia of 1.2 kg m². Each wheel pushes with 5 N at most, 0.24 m
from the center. The friction is 10 N for each m/s, so the top speed is 1 m/s.

`launch/gazebo_robot.launch.py` starts the same robot in Gazebo. Its numbers are in
`urdf/dynamics_robot.urdf.xacro`.

`launch/show_robot.launch.py` shows it in RViz, with its links and frames.

## Run the model

```bash
ros2 run robot_dynamics_py run_model
ros2 run robot_dynamics_py run_model --mass 40        # a loaded robot
ros2 run robot_dynamics_py run_model --dt 5 --seconds 20 --every 5    # a too large time step
```

## Compute the force from the model

```bash
ros2 run robot_dynamics_py open_loop                       # the robot follows the plan
ros2 run robot_dynamics_py open_loop --real-mass 40        # a load: the robot is late
ros2 run robot_dynamics_py open_loop --real-friction 20    # a soft carpet: too slow, forever
```

The force never looks at the real speed, so it cannot correct the difference. For this, we need feedback.

## Correct the force with feedback

```bash
ros2 run robot_dynamics_py closed_loop --real-mass 40        # the load is corrected
ros2 run robot_dynamics_py closed_loop --real-friction 20    # 0.46 m/s: a small error stays
```

## Run the node

```bash
ros2 run robot_dynamics_py robot_sim
ros2 topic pub -r 10 /cmd_vel geometry_msgs/msg/TwistStamped "{twist: {linear: {x: 0.5}}}"
ros2 topic echo /odom --field twist.twist.linear.x
```

Parameters: `mass`, `inertia`, `friction`, `max_wheel_force`. For example `--ros-args -p mass:=40.0`.

## The same robot in Gazebo

```bash
ros2 launch robot_dynamics_py gazebo_robot.launch.py
ros2 launch robot_dynamics_py gazebo_robot.launch.py mass:=40.0 gui:=false
ros2 topic pub -r 10 /cmd_vel geometry_msgs/msg/TwistStamped "{twist: {linear: {x: 0.5}}}"
```

Arguments: `mass`, `inertia`, `effort`, `gui`. Measured on ROS 2 Jazzy:

| Test | `robot_sim` | Gazebo |
|---|---|---|
| 20 kg, command 0.5 m/s, speed after 1 s | 0.40 m/s | 0.40 m/s |
| 40 kg, command 0.5 m/s, speed after 1 s | 0.22 m/s | 0.22 m/s |
| command 1 rad/s, turning speed after 0.5 s | 0.89 rad/s | 0.83 rad/s |

With `inertia:=12.0` Gazebo refuses the robot (`invalid inertia`), because no real body can have it:
`izz` cannot be larger than `ixx + iyy`. With `inertia:=0.12` there is no error, but the robot turns
too quickly. The warning of `kdl_parser` about the root link is not a problem here.

The Python model is simple: the friction only grows with the speed, the wheels never slip, and the motors
answer immediately.
