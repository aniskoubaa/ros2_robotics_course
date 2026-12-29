# simple_model

The code of the live coding video "Write a Robot Model in Python" (course 2, unit Robot Dynamics).
A small program computes how a robot speeds up, before we build it. Then we compare a light and a heavy robot.

```bash
ros2 run simple_model model
```

| Function | What it does |
|---|---|
| `acceleration(speed, mass)` | the push minus the friction, divided by the mass |
| `step(speed, position, mass)` | the new speed and the new position after one time step |
| `run(mass, seconds)` | many steps, from the start; it returns all times and speeds |
| `plot(masses)` | one speed curve for each mass |

The push is 10 N, the friction is 10 N for each m/s, and the time step is 0.1 s. So the top speed is 1 m/s for each mass.

Try it: change `DT` to 5.0. Do you believe the curve?
