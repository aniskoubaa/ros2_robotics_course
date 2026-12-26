# diff_drive_driver_py

Course 2, unit *Build a Robot Driver*: a ROS 2 driver for one motor, then for a differential drive
robot. No hardware is needed: `sim_board` is a simulated motor board on a virtual serial port.

| Executable / launch | What it does |
|---|---|
| `sim_board` | simulated board on `/tmp/motor_board` (`--motors 2` for a robot, `--battery 10` for a weak battery, `--pid` to keep the speed) |
| `motor_driver` | `/wheel_speed` (`std_msgs/Float64`, rad/s) to the serial port |
| `diff_drive_driver` | `/cmd_vel` (`TwistStamped`) to two wheels; encoder ticks to `/joint_states`, `/odom` and TF |
| `launch/robot.launch.py` | the robot driver with `config/robot.yaml` (`sim:=true` starts the simulated board, `rviz:=true` shows the robot and its path) |

## One motor

```bash
ros2 run diff_drive_driver_py sim_board
ros2 run diff_drive_driver_py motor_driver --ros-args -p port:=/tmp/motor_board
ros2 topic pub -r 10 /wheel_speed std_msgs/msg/Float64 "{data: 10.0}"
```

The board prints `duty   50 %  wheel  10.0 rad/s`. Stop the last command: after 0.5 s the driver
sends zero, and the wheel stops.

## The program on the microcontroller

`firmware/motor_board/motor_board.ino` is the program for an Arduino Uno and one motor. Open it in
the Arduino IDE, and upload it (stop the ROS driver first). Pins: 5 PWM, 4 direction, 2 and 3
encoder A and B.

Test it without ROS: Serial Monitor, 115200 baud, line ending *New Line*. Type `M 10.00` one time:
the motor turns for about half a second, and the ticks go up. If the ticks go down, exchange the
encoder wires A and B.

## Keep the wheel speed

`firmware/motor_board_pid/motor_board_pid.ino` is the same program with a PID controller (KP 0.05,
KI 0.3, KD 0): the board measures the speed with the ticks, and corrects the duty cycle 50 times
per second. Measured on an emulated Uno, with a 10 V battery and the command `M 10.00`:

| Program | Duty cycle | Wheel speed |
|---|---|---|
| `motor_board.ino` | 50 % | 8.3 rad/s |
| `motor_board_pid.ino` | 60 % | 10.0 rad/s |

At 100 % there is no more power: the command `M 20.00` gives 16.7 rad/s with 10 V. On a real motor,
start with these gains and tune them. If the wheel runs at full speed and never slows down, stop
the power, and exchange the encoder wires A and B.

Without hardware: `ros2 run diff_drive_driver_py sim_board --battery 10 --pid`

## A robot with two wheels

```bash
ros2 launch diff_drive_driver_py robot.launch.py sim:=true
ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -p stamped:=true
```

Add `rviz:=true` to the launch command to see the robot and its path. `urdf/robot.urdf` is only a
picture for RViz: the driver reads its numbers from `config/robot.yaml`.

**Project:** drive a square of 1 m with this driver, [labs/c2_project1_drive_a_square.md](../../labs/c2_project1_drive_a_square.md).

## The protocol (115200 baud, one line of text for each message)

| Direction | Line | Meaning |
|---|---|---|
| computer to board | `M 10.00` or `M 9.00 11.00` | speed of each wheel, rad/s |
| board to computer | `E 5230 132 -7` | board time in ms, then the ticks of each encoder |

The driver and the board both stop the motors when no command arrives for 0.5 s.

`Permission denied: '/dev/ttyACM0'` with a real board: `sudo usermod -aG dialout $USER`, then log
out and log in again.

Tested on ROS 2 Jazzy with the simulated board (2026-12-26). The firmware was compiled for an Arduino
Uno, and tested on an emulated Uno with a simulated motor. Not tested on a real board yet.
