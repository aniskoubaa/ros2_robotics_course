# simple_kalman

The code of the live coding video "Write a Kalman Filter" (course 2, unit Sensors and State Estimation).
A car drives on a road. The wheels measure each move, 3 % too much. The GPS measures the position, with noise.
The filter uses both sensors.

```bash
ros2 run simple_kalman road                    # terminal 1: a window with the car, like turtlesim
ros2 run simple_kalman filter                  # terminal 2: the filter, and the car starts
ros2 param set /road ice true                  # the wheels slip 2 meters at step 40
```

| File | Function | What it does |
|---|---|---|
| `filter.py` | `predict(x, P, move)` | moves the guess, and the doubt grows |
| `filter.py` | `update(x, P, gps)` | pulls the guess to the GPS, and the doubt shrinks |
| `filter.py` | `Filter` | calls `predict` for each message of the wheels, and `update` for each GPS message |
| `road.py` | | the car, the two sensors and the window (ready, not written in the video) |

There is no GPS in the tunnel, so only `predict` runs there, and the doubt grows. With `Q = 0.0` the filter is too
sure: after the ice it ignores the GPS, and it stays wrong.

Try it: `R = 3.0`, ten times larger. Watch the green line and the green band.
