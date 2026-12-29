# turtle_motion_cpp

Course 2, lesson "Turtlesim Motion in C++": the turtlesim motion nodes in C++.

| Executable | What it shows |
|---|---|
| `mover_timed` | `std::chrono` timing: stop after `distance` meters at `speed` m/s (`-p distance:= -p speed:=`) |
| `go_to_goal` | subscriber for the pose, timer for the P controller (`-p x:= -p y:= -p k_linear:= -p k_angular:=`) |

Corrected against the slide: the elapsed time is a `double` (the slide counted whole seconds), the
node is named `turtlesim_mover`, and a zero `Twist` stops the turtle before shutdown.

Measured on ROS 2 Jazzy: `mover_timed -p distance:=1.0` stops at an estimate of 1.05 m;
`go_to_goal -p x:=2.0 -p y:=8.0` from the center takes about 4 s and stops at (2.10, 7.99).
Tests: `test/test_go_to_goal_math.cpp` (gtest: distance, wrapped heading error).
