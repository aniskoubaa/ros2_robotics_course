# reactive_nav_py: reactive obstacle avoidance (course 2, module "Reactive Obstacle Avoidance")

A TurtleBot3 drives around without a map and without a goal, and never touches anything. It only
reads its laser. Lesson "Obstacle Avoidance on TurtleBot3" explains every line.

```bash
ros2 launch course_worlds avoid_world.launch.py      # terminal 1: the arena in Gazebo
ros2 run reactive_nav_py obstacle_avoider            # terminal 2
```

## Files

| File | What it does |
|---|---|
| `scan_sectors.py` | One range is VALID, NO_RETURN (`+inf`) or INVALID (`nan`, too close, too far). A sector is CLEAR, BLOCKED or **UNKNOWN** (fewer than half of its beams are valid or no-return). Unknown is never clear. |
| `avoid_logic.py` | Two states, FORWARD and TURN. Turn below 0.50 m, drive again above 0.70 m (hysteresis). The turn side is chosen once. An unknown front stops the robot. |
| `watchdog.py` | No scan for 0.5 s: the robot is blind, so it stops. |
| `cmd_vel.py` | Publishes the type `/cmd_vel` really carries (`TwistStamped` on the Jazzy TurtleBot3, `Twist` on turtlesim): a publisher of the wrong type matches nobody and prints no error. |
| `scan_decision.py` | Lesson "Reading the Laser Scan": reads the scan and prints `DRIVE`, `TURN LEFT`, `TURN RIGHT` or `STOP`. It uses the sectors and the 0.50 m of the avoider, and it does not move the robot. |
| `obstacle_avoider.py` | The thin node: one scan in, one command out; a 10 Hz timer for the watchdog; zero velocity five times on Ctrl+C or SIGTERM. |
| `fake_scan.py` | A test tool: publishes a synthetic `/scan` (`pattern:=covered`, `below_min`, `no_return`, `wall`, `open`; `stop_after:=3.0`). |

The C++ version of the same rules is `reactive_nav_cpp`.

## Try the rules without a simulator

```bash
ros2 run reactive_nav_py obstacle_avoider                                   # terminal 1
ros2 run reactive_nav_py fake_scan --ros-args -p pattern:=covered           # terminal 2
```

Measured on ROS 2 Jazzy (the log of terminal 1, one line per pattern):

```
[WARN] [obstacle_avoider]: STALE: no /scan yet -> stop
[WARN] [obstacle_avoider]: UNKNOWN: front nearest inf m, 0 valid, 0 no-return, 40 invalid -> stop    (covered)
[INFO] [obstacle_avoider]: FORWARD: front 2.00 m                                                     (open)
[INFO] [obstacle_avoider]: TURN: front 0.30 m, turning left                                          (wall)
[WARN] [obstacle_avoider]: STALE: no /scan for 0.6 s -> stop                                         (laser stops)
[INFO] [obstacle_avoider]: shutdown: zero velocity sent 5 times                                      (Ctrl+C)
```

The front sector −20° … +20° holds 40 beams of the 360-beam TurtleBot3 scan, not 41: beam 340
is at −20.000000000000004°, just outside.

## Measured in Gazebo

World `avoid_arena`, 5 minutes per run, ROS 2 Jazzy + Gazebo Harmonic (headless, real time),
measured by `course_labs c2_lab2_monitor` (ground truth from Gazebo):

| Node | Time | True path | Clearance (smallest laser reading) | Close calls (< 0.20 m) | Bumps |
|---|---|---|---|---|---|
| `reactive_nav_py obstacle_avoider` | 300 s | 36.1 m | 0.149 m | 3 | 0 |
| `reactive_nav_cpp obstacle_avoider` | 300 s | 39.6 m | 0.201 m | 0 | 0 |

The two nodes print the same decisions in the same order at the start (FORWARD 0.93 m, TURN
right at 0.47 m, FORWARD 1.55 m, TURN right, …); later the runs drift apart, because a turn
that ends one scan earlier sends the robot on a slightly different line.

The close calls are side swipes: the front sector is only ±20°, so an obstacle that passes
beside the robot is never "ahead". Lab `c2_lab2` asks the student to explain this and to fix
it.

![the Python avoider's true path, 5 minutes](doc/avoid_run.png)

## Tests

`colcon test --packages-select reactive_nav_py`: the four cases of the course review (all `nan`,
all below `range_min`, all `+inf`, a real obstacle), the hysteresis boundaries, the turn side,
the watchdog with a fake clock, and the real node on a ROS 2 graph (forward, unknown, watchdog,
Ctrl+C).
