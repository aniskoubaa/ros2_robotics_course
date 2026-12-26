# Course 2, Project 2: write a complete ROS 2 driver

**Goal:** you receive a new differential drive robot, and the data sheet of its motor board. You write
the complete ROS 2 driver: from `/cmd_vel` to the motors, and from the encoders to `/odom`.

**You need no hardware.** The motor board is simulated on a virtual serial port.

**Lessons it applies:** the whole unit *Build a Robot Driver*.

**You will write:** TODO 1-15 in the package `src/my_robot_driver_py`: the protocol, the mathematics,
the parameters, the launch file and the node.
**You will submit:** your package and `labs/submission/c2_project2/REPORT.md`.
**Time:** about 5 hours. You can stop after each step.

The package `diff_drive_driver_py` of the lessons is your example. Read it, but do not copy it: this
robot has another board, other units and other signs.

## The system

```
teleop, Nav2 ...  --/cmd_vel-->  YOUR DRIVER  --speeds, text lines-->     motor board, 2 motors
RViz, Nav2 ...    <--/odom, TF, /joint_states, /battery_state--  YOUR DRIVER  <--ticks, battery--  motor board
```

| Topic | Type | Direction |
|---|---|---|
| `/cmd_vel` | `geometry_msgs/TwistStamped` | in |
| `/odom` | `nav_msgs/Odometry`, frames `odom` and `base_link` | out, for each answer of the board |
| `/tf` | `odom` to `base_link` | out |
| `/joint_states` | `sensor_msgs/JointState`, `wheel_left_joint` and `wheel_right_joint` | out |
| `/battery_state` | `sensor_msgs/BatteryState`, the voltage | out |

## The data sheet of the robot

![The robot without its cover: two mirrored motors, and one motor board (picture generated with AI)](images/c2_project2_robot.png)

| | |
|---|---|
| Wheel diameter | 80 mm |
| Distance between the wheels | 240 mm |
| Encoder | 28 ticks for one turn of the motor |
| Gear ratio | 50 (50 turns of the motor for one turn of the wheel) |
| Maximum speed | 3342 ticks per second |
| Serial port | `/tmp/robot_board`, 115200 baud, text lines that end with `\n` |

**Computer to board:** `V <left> <right>`, the speed of each motor in **ticks per second**, whole numbers.

**Board to computer**, 20 times per second: `S <ms> <left> <right> <battery>`

| Field | Meaning |
|---|---|
| `ms` | the time of the board, in milliseconds |
| `left`, `right` | the encoder counters, 16 bits: from -32768 to 32767. After 32767 comes -32768. |
| `battery` | the battery voltage, in **millivolts** |

Read these five notes two times. Each one is a mistake that people make on real robots:

1. **The right motor is mounted as a mirror of the left one.** To drive forward, the left motor
   turns with a positive speed, and the right motor with a **negative** speed. Its counter also goes down.
2. **The counters do not start at zero**, and they jump from 32767 to -32768.
3. **A line that asks for more than 3342 ticks per second is ignored.** The motors keep the last speed.
4. **The board has no time limit.** It keeps the last speed forever, also when your driver is dead.
   Your driver must stop the robot.
5. **Some lines are damaged.** Your driver must ignore them, and continue.

Example: `V 1671 -1671` drives the robot straight, at 0.30 m/s.

## Step 1: get the code (5 min)

```bash
cd ~/ros2_ws/src/ros2_robotics_course
git pull
rosdep install -i -y --from-paths src       # installs what is new
./course build
```

First time with the course repository? Follow [docs/setup.md](../docs/setup.md).

## Step 2: the parts without ROS (90 min)

| TODO | File | You write |
|---|---|---|
| 1, 2 | `my_robot_driver_py/protocol.py` | write a command line, read an answer line |
| 3, 4 | `my_robot_driver_py/kinematics.py` | robot speeds to wheel speeds, and back |
| 5 | same file | the limit: both wheels slower by the same factor |
| 6 | same file | the difference of two 16-bit counters |
| 7 | same file | the new position |
| 8 | `config/robot.yaml` | the four numbers, in the units of the comments |

Test after each TODO. You do not need the robot:

```bash
./course check c2_project2
```

All 27 checks must pass before you continue.

## Step 3: from ROS to the board (60 min)

| TODO | File | You write |
|---|---|---|
| 9 | `launch/robot.launch.py` | start your driver with `config/robot.yaml` |
| 10 | `my_robot_driver_py/driver.py` | subscription, publishers, two timers |
| 11, 12 | same file | keep the command, then send it 20 times per second |

Test it with the board alone. It prints the real motion of the robot:

```bash
ros2 run course_labs c2_project2_board                # terminal 1
ros2 launch my_robot_driver_py robot.launch.py        # terminal 2
ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -p stamped:=true    # terminal 3
```

Hold the key `i`. Both wheels must have a **positive** speed in terminal 1.
Release the key: the wheels must stop after about half a second.

## Step 4: from the board to ROS (90 min)

| TODO | You write in `driver.py` |
|---|---|
| 13 | ticks to wheel angles, wheel speeds, robot speeds and position |
| 14 | the four messages |
| 15 | stop the motors when the driver ends |

See your robot: start the launch file with `rviz:=true`, and drive with the keyboard. The path in RViz
must look like the numbers in terminal 1.

## Step 5: the acceptance test (15 min)

Stop all the terminals. The monitor starts its own board, so start it **first**:

```bash
./course monitor c2_project2                          # terminal 1: wait for "monitor ready"
ros2 launch my_robot_driver_py robot.launch.py        # terminal 2: your driver
```

The monitor drives the robot, and compares your topics with the **real** motion of the simulated
robot. At the end, it asks you to stop your driver with Ctrl-C.

## The project is successful when

- `./course check c2_project2` passes all 27 checks, **and**
- the monitor prints `RESULT: PASS`: 10 of 10 tests.

| Test | It is good when |
|---|---|
| straight, turn, the limit | the real wheel speeds are correct (0.15 rad/s) |
| the time limit | the robot still drives after 0.3 s without commands, and it is stopped after 1.8 s |
| `/odom` position | less than 0.05 m and 3 degrees from the real robot |
| `/odom` message | correct frames, about 20 messages per second |
| TF, `/joint_states`, `/battery_state` | the same position, wheel angles to 0.1 rad, volts |
| Ctrl-C | the wheels are stopped after the end of your driver |

The reference solution is 0.017 m from the real robot (measured on ROS 2 Jazzy).

## Bonus

Drive the square of [project 1](c2_project1_drive_a_square.md) with **your** driver: start
`c2_project2_board`, your launch file, `./course monitor c2_project1`, and your square program. You
change nothing in the square program. Why is this possible?

## Troubleshooting

| Problem | Cause and fix |
|---|---|
| `could not open port /tmp/robot_board` | Start the board or the monitor before your driver. |
| `Write the numbers of the robot in config/robot.yaml` | TODO 8 is not finished. |
| The launch file starts nothing | TODO 9 is not finished. |
| The monitor stays at `monitor ready` | It waits for `/odom`: TODO 10, 13 and 14. |
| The robot turns in place when it should go straight | The sign of the right motor (note 1). |
| `ignored lines` goes up in the board | A bad line, or a speed over the limit (note 3). |
| The position in RViz suddenly jumps far away | The counter passed 32767 (note 2, TODO 6). |
| A change in the code has no effect | Run `./course build`, and start your driver again. |

## Submit

Fill in `labs/submission/c2_project2/REPORT.md`, then:

```bash
./course submit c2_project2 <your ID>
```
