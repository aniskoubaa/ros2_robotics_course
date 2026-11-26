# tf2_examples_py — TF2 in Python (course 3, module 1)

| Executable | What it shows | Lesson |
|---|---|---|
| `static_broadcaster` | a laser bolted on the robot: one transform on `/tf_static` | 1c |
| `dynamic_broadcaster` | `map -> base_link` sent at 20 Hz (robot at (2, 1), yaw 90°; `turn_rate_deg` to turn) | 1a |
| `point_listener` | moves the point (1.5, 0.5) of `base_link` into `map`, with TF2 and by hand | 1a |
| `rpy_quaternion` | roll-pitch-yaw ↔ quaternion with `tf_transformations` (the lesson script, fixed) | 1c |
| `turtle_broadcaster` | turns `/turtleN/pose` into the frame `world -> turtleN` | 1b |
| `turtle_follower` | spawns turtle2 and drives it toward turtle1 using only TF2 | 1b |
| `launch/turtle_follow.launch.py` | turtlesim + two broadcasters + the follower | 1b |

```bash
ros2 run tf2_examples_py dynamic_broadcaster        # terminal 1
ros2 run tf2_examples_py point_listener             # terminal 2
ros2 launch tf2_examples_py turtle_follow.launch.py
ros2 run turtlesim turtle_teleop_key                # drive turtle1, turtle2 follows
```

`frames.py` holds the formulas of lessons 1a and 1c (no ROS); `test/test_frames.py` checks them
against the lesson numbers and against `tf_transformations`.

**Measured on ROS 2 Jazzy (2026-11-03):** `point_listener` prints `(1.50, 2.50)` in map, by TF2
and by hand. `static_broadcaster` with `yaw_deg:=90.0` → `tf2_echo base_link laser`: translation
`[0.100, 0.000, 0.200]`, quaternion `[0, 0, 0.707, 0.707]`. Turtle follow: after turtle1 drove a
circle for 8 s and stopped, `tf2_echo turtle2 turtle1` gave `[0.487, 0, 0]` to `[0.498, 0, 0]`:
turtle2 stops 0.5 m behind (its threshold). `view_frames`: `world -> turtle1`, `world -> turtle2`.
`colcon test`: 12 tests pass (unit tests + flake8, line length 99; pep257 is not run because
lecture-style methods have no docstrings).

The lesson's second hand-written quaternion `(-3.88e-06, 0.00159, 0.00140, 0.0)` has length
0.0021, not 1; `rpy_quaternion` normalises it before converting.
