# simple_pid

The code of the live coding video "Write a PID Controller" (course 2, unit Actuators, Dynamics and Control).
A small drone moves only up and down. The controller brings it to 10 meters, and holds it there.

```bash
ros2 run simple_pid drone                      # terminal 1: a window with the drone, like turtlesim
ros2 run simple_pid pid                        # terminal 2: the controller, and the drone flies
```

| File | Function | What it does |
|---|---|---|
| `pid.py` | `limit(thrust)` | keeps the thrust between 0 and 30 newtons |
| `pid.py` | `control()` | 50 times per second: the error, then `KP * error + KI * sum + KD * change` |
| `pid.py` | `change(error)` | how fast the error changes, for D |
| `pid.py` | `add(error)` | adds the error to the total: the sum of all errors until now, for I |
| `drone.py` | | the drone and the window (ready, not written in the video) |

| Gains | The flight |
|---|---|
| `KP = 1` | the thrust is almost only the weight: 0.2 m |
| `KP = 4` | fast, it swings, and it stays at 7.55 m |
| `KP = 4, KD = 3` | no swings, but still 7.55 m |
| `KP = 4, KI = 1, KD = 3` | it stays at 10 m |

Try it: `KI = 3.0`. How high does the drone go, before it comes back to 10 meters?
