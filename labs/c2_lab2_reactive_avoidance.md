# Course 2, Lab 2: wander without hitting anything

**Goal:** your program drives a TurtleBot3 around a room full of obstacles for five minutes
without touching anything, using only its laser. It must also stop when the laser gives no
evidence: a covered or broken laser must never look like open space.

**Lessons it applies:** *Reading the Laser Scan* and *Obstacle Avoidance on TurtleBot3* (
sectors, valid / no-return / invalid beams, two thresholds, the scan watchdog, the stop on
Ctrl+C).

**You will write:** five small functions (TODO 1a, 1b, 2a, 2b, 3) in
`src/course_labs/course_labs/c2_lab2_avoider.py`.
**You will submit:** `labs/submission/c2_lab2/REPORT.md` and your monitor results.

| Part | What | Time |
|---|---|---|
| A | TODO 1 and 2: from a scan to three sector reports | 35 min |
| B | TODO 3: the decision, then a first run in the arena | 35 min |
| C | Measure three settings with the monitor | 35 min |
| D | Questions | 15 min |

## Before you start

- The course repository is built in `~/ros2_ws` (see `docs/setup.md`), and every terminal has
  run `source ~/ros2_ws/install/setup.bash`.
- You know `ros2 topic echo` (course 1, module 7) and what a `LaserScan` holds (lesson *Reading the Laser Scan*).

The arena (`ros2 launch course_worlds avoid_world.launch.py`) is a 6 m × 6 m room with eight
obstacles, two of them 0.8 m apart (a narrow passage). The robot starts in the middle, facing a
cylinder 0.9 m ahead.

![the avoidance arena: gray walls, orange boxes, blue cylinders, the purple narrow passage](images/c2_avoid_arena.png)

## The program

Every scan (5 per second on the TurtleBot3), three steps:

```
SENSE   front = sector_report(scan, -20, 20)      TODO 1, 2
        left  = sector_report(scan,  20, 60)
        right = sector_report(scan, -60, -20)
DECIDE  v, omega = avoider.decide(front, left, right)   TODO 3
ACT     publish (v, omega) on /cmd_vel           written for you
```

The node around it is written for you: it publishes the type `/cmd_vel` really carries
(`geometry_msgs/msg/TwistStamped` on the Jazzy TurtleBot3), sends zero velocity when no scan has
arrived for 0.5 s, and sends zero velocity five times when you press Ctrl+C.

## Part A: from a scan to sector reports (35 min)

**TODO 1a `classify_range(r, range_min, range_max)`**: one reading is VALID, NO_RETURN (`+inf`:
nothing within `range_max`) or INVALID (`nan`, `-inf`, too close, too far). Test `nan` first:
every comparison with `nan` is False.

**TODO 1b `beam_angle_deg(scan, i)`**: the angle of beam *i*, in degrees, folded into
−180 … 180. Use `scan.angle_min`; do not assume beam 0 points ahead.

**TODO 2a `sector_report(scan, from_deg, to_deg)`**: count the beams of the sector by kind, and
keep the nearest VALID range.

**TODO 2b `SectorReport.status(threshold)`**: UNKNOWN when fewer than half the beams are VALID or
NO_RETURN; otherwise CLEAR or BLOCKED.

```bash
cd ~/ros2_ws/src/ros2_robotics_course
./course check c2_lab2          # or: python3 -m pytest labs/tests/test_c2_lab2.py -v
```

The checks of TODO 1 and 2 must pass (TODO 3 fails until Part B).

## Part B: the decision (35 min)

**TODO 3 `Avoider.decide(front, left, right)`**: the lesson's two states, plus two
improvements. Follow 3a to 3d in the docstring:

```
front UNKNOWN                        -> stop, keep the state
FORWARD and front < STOP_DIST (0.50) -> TURN, side chosen ONCE (the more open one)
TURN and front > CLEAR_DIST (0.70)   -> FORWARD
TURN:     v = 0, omega = +-TURN_SPEED
FORWARD:  v slows from 0.18 down to 0.06 m/s between 1.20 m and 0.50 m
          omega = SIDE_GAIN * (left - right): steer toward the open side
```

When `./course check c2_lab2` passes, run it:

```bash
./course sim avoid                               # terminal 1 (or: ros2 launch course_worlds avoid_world.launch.py)
ros2 run course_labs c2_lab2_avoider             # terminal 2
```

**What you should see:** the robot drives toward the cylinder, slows down, turns on the spot,
and drives off. Terminal 2 prints one line per second:
`front  0.88  left  1.64  right  2.08  FORWARD v=0.10 omega=-0.18` (the first line of the
reference run).

**Predict, then try (no simulator):** stop the simulator, start your avoider, and in a second
terminal publish a "covered laser" (every beam `nan`):

```bash
ros2 run reactive_nav_py fake_scan --ros-args -p pattern:=covered     # terminal 2
ros2 topic echo /cmd_vel --field twist                            # terminal 3
```

What does your node publish, and which rule decides it? Then try `-p pattern:=wall` (every beam
0.30 m) and `-p pattern:=open` (2.0 m).

## Part C: measure (35 min)

The monitor watches the run for 5 minutes and writes the numbers for your report. It uses
`/ground_truth`, where Gazebo says the robot REALLY is.

```bash
./course sim avoid                               # terminal 1, a fresh world for each run
./course monitor c2_lab2 --minutes 5             # terminal 2: start it first
ros2 run course_labs c2_lab2_avoider             # terminal 3
```

| Run | Setting |
|---|---|
| C1 | the reference values |
| C2 | `CLEAR_DIST = 0.50` (one threshold: no hysteresis) |
| C3 | `STOP_DIST = 0.30`, `CLEAR_DIST = 0.45` |

Copy each summary into the report. **Predict before you run:** in which run do you expect close
calls? In which run does the robot switch between FORWARD and TURN most often?

**Reference numbers** (one run each, 5 minutes, ROS 2 Jazzy, Gazebo Harmonic, this arena,
measured with this monitor):

| Program | Distance | Clearance | Close calls | Bumps |
|---|---|---|---|---|
| the lab's reference solution (settings C1) | 40.8 m | 0.241 m | 0 | 0 |
| the lesson's avoider (`ros2 run reactive_nav_py obstacle_avoider`) | 36.1 m | 0.149 m | 3 | 0 |

Your numbers will differ (every run takes a slightly different line), but with the reference
values you should see no bumps and a clearance well above 0.15 m.

## Troubleshooting

| Problem | Cause and fix |
|---|---|
| `NotImplementedError: TODO 3` | A TODO is still empty. Run `./course check c2_lab2`. |
| The robot does not move, the log says nothing | The world is not running, or the terminals use different `ROS_DOMAIN_ID`s: `printenv ROS_DOMAIN_ID` in both. |
| The robot does not move, `front nan` or `UNKNOWN` | TODO 1a or 2b: a valid range is classified INVALID. |
| The robot spins in place for ever | TODO 3: the turn side is chosen on every scan, or TURN never ends (check `CLEAR_DIST`). |
| The robot drives into a wall at an angle | The wall is outside the front sector until it is too late. Try a wider `FRONT`, and explain it in D3. |
| The monitor prints nothing | Start it **before** the robot moves, in the same `ROS_DOMAIN_ID`, with the world running. |

## Completion criterion

`./course check c2_lab2` passes every check, and run C1 lasts 5 minutes with **0 bumps** and a
clearance above 0.15 m. Fill in `labs/submission/c2_lab2/REPORT.md`.
