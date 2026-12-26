# Course 2, Project 1: drive a square with your own driver

**Goal:** your program drives a robot along a square of 1 m. The robot starts at one corner, and it
comes back to the same corner. It uses the ROS 2 driver of the unit *Build a Robot Driver*.

**You need no hardware.** The motor board is simulated, and RViz shows the robot.

**Lessons it applies:** the unit *Build a Robot Driver* (`/cmd_vel`, `/odom`), and proportional
control from the first module.

**You will write:** five small functions (TODO 1-5) in
`src/course_labs/course_labs/c2_project1_square.py`. Everything else is given.
**You will submit:** your code and `labs/submission/c2_project1/REPORT.md`.
**Time:** about 90 minutes.

![The robot in RViz after a good run](images/c2_project1_square.png)

## The system

```
your program  --/cmd_vel-->  diff_drive_driver  --serial line-->  simulated motor board
your program  <--/odom-----  diff_drive_driver  <--ticks--------  simulated motor board
```

Your program does not know the wheels, the ticks or the board. It reads a position, and it sends a
velocity. This is why we wrote a driver.

## The algorithm

The program is always in one of three states: `straight`, `turn` or `done`.

```
repeat for each /odom message:
    straight:  go forward and keep the direction
               less than 1 cm left?          -> turn
    turn:      turn left in place, up to the direction of the next side
               less than 1 degree left?      -> straight, next side
                                                (after the fourth turn: done)
```

The speed is **proportional** to what is left: far from the corner the robot is fast, and near the
corner it is slow.

## Step 1: get the code (5 min)

```bash
cd ~/ros2_ws/src/ros2_robotics_course
git pull
rosdep install -i -y --from-paths src       # installs what is new
./course build
```

First time with the course repository? Follow [docs/setup.md](../docs/setup.md).

## Step 2: look at the robot (10 min)

```bash
./course sim driver                                  # terminal 1: driver, board and RViz
ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -p stamped:=true    # terminal 2
```

Hold the key `i`, then `u`, then `j`. The orange line in RViz is the path from `/odom`. Then stop
both terminals with Ctrl-C.

## Step 3: write the five functions (45 min)

| TODO | Function | It answers the question |
|---|---|---|
| 1 | `distance(x0, y0, x, y)` | How far did we go on this side? |
| 2 | `angle_error(goal, theta)` | How much do we still have to turn? |
| 3 | `straight_command(distance_left, error)` | Which speeds on a side? |
| 4 | `turn_command(error)` | Which speeds in a corner? |
| 5 | `next_step(state, side, distance_left, error)` | What do we do now? |

**The trap is in TODO 2.** The robot looks at 179°, and the goal is −179°. A simple subtraction gives
−358°: almost a full turn to the right. The correct answer is +2°: a very small turn to the left.

Test your functions after each TODO. You do not need the robot for this:

```bash
./course check c2_project1
```

## Step 4: drive the square (15 min)

Start the three terminals **in this order**. Restart terminal 1 before each run, so the robot starts
at the origin.

```bash
./course sim driver                                  # terminal 1
./course monitor c2_project1                         # terminal 2: wait for "monitor ready"
ros2 run course_labs c2_project1_square              # terminal 3: your program
```

**What you should see:** terminal 3 prints `side 1: straight`, `side 1: turn`, and so on, up to
`SQUARE FINISHED`. Two seconds later, the monitor prints its summary.

## The project is successful when

- `./course check c2_project1` passes all the checks, **and**
- the monitor prints `RESULT: PASS`:

| Measure | Limit | Reference solution |
|---|---|---|
| distance between the path and each corner | 0.05 m | less than 0.01 m |
| distance between the start and the end | 0.05 m | less than 0.01 m |
| direction at the end | 3 degrees | about 1 degree |

The reference solution needs about 25 seconds (measured on ROS 2 Jazzy with the simulated board).

## Bonus: a wrong number (15 min)

Imagine that the real distance between the wheels is 0.30 m, but somebody writes
`wheel_distance: 0.25` in `config/robot.yaml` of the driver.

1. Change the file, start again from terminal 1, and drive the square.
2. The monitor still says `PASS`. Why?
3. What would a real robot do on the floor? Compute its real turn at each corner.

Then write 0.30 in the file again.

## Troubleshooting

| Problem | Cause and fix |
|---|---|
| `Package 'course_labs' not found` | Run `source ~/ros2_ws/install/setup.bash` in this terminal. |
| `No executable found` | The file is new in your workspace: run `./course build`. |
| The program prints only `waiting for /odom` | Terminal 1 is not running, or it has another `ROS_DOMAIN_ID`. |
| The robot does not move | TODO 1, 3 or 5 is not finished. Run `./course check c2_project1`. |
| The robot turns and never stops | Look at TODO 2: the angle must be between −180° and +180°. |
| The robot does not stop at the corner | Look at TODO 5: `distance_left < NEAR`. |
| The monitor prints `NOT YET`, but the path looks good | Start the monitor before your program, with the robot at rest. |

## Submit

Fill in `labs/submission/c2_project1/REPORT.md`, then:

```bash
./course submit c2_project1 <your ID>
```
