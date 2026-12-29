# turtle_motion_py

Course 2, modules "Moving the Turtle" and "Feedback and PID Control": moving the turtlesim robot, and PID control.

| Executable | Lesson | What it shows |
|---|---|---|
| `mover` | Turtlesim Motion in Python | publish a constant `Twist` twice per second; one zero `Twist` on Ctrl-C |
| `mover_timed` | Stopping Conditions | stop after a distance estimated as speed × time (open loop) |
| `pose_reader` | Robot Pose and Distance | subscribe to `/turtle1/pose`, keep a `RobotPose`, print the distance from the start |
| `move_rotate` | Move and Rotate | `move(0.5, 2.0)`, `rotate(90°)`, `move` again |
| `go_to_goal` | Go to Goal; P-Control and Feedback | two P controllers (`-p x:= -p y:= -p k_linear:= -p k_angular:=`) |
| `spiral` | Spiral and Grid Motion | growing forward speed, constant turning speed; stops at the first margin |
| `grid` | Spiral and Grid Motion | lawn-mower pattern from `move` and `rotate` (`-p lane:=2.0`) |
| `drone_altitude` | Feedback and PID Control | a 1-D drone: `/drone/thrust` in, `/drone/altitude` out |
| `pid_altitude` | PID in Python, and How to Tune It | PID node (`-p kp:= -p ki:= -p kd:= -p setpoint:=`) |

```bash
ros2 run turtlesim turtlesim_node
ros2 run turtle_motion_py go_to_goal --ros-args -p x:=9.0 -p y:=9.0
```

## Corrections against the slide code

- `go_to_goal`: the heading error is wrapped into [-π, π] (`normalize_angle`).
- `rotate`: the angle is summed step by step (wrapped), so it works across ±π.
- `spiral`: the loop test uses **and**: it stops at the first margin.
- `grid`: speeds respect the limits of `move` (0.5 m/s) and `rotate` (30°/s); `rotate` gets the
  angle first, then the speed. The pattern is a true lawn-mower.
- `RoboCleaner` subscribes to the pose with queue depth 1: with depth 10 the loop read poses up to
  160 ms old, and `rotate(90)` really turned 94.6°; with depth 1 it turns 90.2°.
- Every node stops the turtle on Ctrl-C.

## Measured on ROS 2 Jazzy (turtlesim, 2026-11-03)

| Run | Result |
|---|---|
| `mover_timed -p distance:=2.0` | estimate 2.10 m when it stops; real distance 1.95 m (x 5.54 → 7.49) |
| `move_rotate` | moved 2.00 m, rotated 90.2°, moved 2.01 m; final θ = 1.575 rad |
| `go_to_goal 9, 9` | 4 s, stops at (8.95, 8.92), error 0.10 m |
| `go_to_goal 1, 5` (goal behind) | first heading error −173°, turns right on a curve, stops at (1.09, 4.96) |
| `spiral` | 21 s, ends at x = 0.47 (first margin), v reached 9.5 m/s |
| `grid -p lane:=2.0` | 143 s, ends at (9.98, 8.93), every turn 90.2–90.7° |
| PID on the drone (setpoint 10 m), `test/test_pid.py` | P kp=4: settles at 7.55 m (error m·g/kp = 2.45 m), peak 10.73 m; PI kp=4 ki=1: settles at 10.00 m, peak 13.14 m; PID kp=4 ki=1 kd=3: 10.00 m, peak 10.33 m |

Tests: `colcon test --packages-select turtle_motion_py` (pose math, PID behavior, flake8).
