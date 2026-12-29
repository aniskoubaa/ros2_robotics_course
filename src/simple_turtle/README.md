# simple_turtle: move and rotate with small functions

The code of the live coding video "Write a Turtle Mover" (course 2, unit Moving the Turtle). The
turtle drives a distance, turns an angle, and draws a triangle. It never counts the time: it
measures its pose.

```bash
ros2 run turtlesim turtlesim_node    # terminal 1
ros2 run simple_turtle draw          # terminal 2
```

| File | Function | Job |
|---|---|---|
| `mover.py` | `new_pose()` | waits for a new pose, and returns it |
| `mover.py` | `send(forward, turn)` | sends one velocity |
| `mover.py` | `stop()` | sends zero until the turtle stands still |
| `mover.py` | `move(distance)` | drives forward, and stops after this distance in meters |
| `mover.py` | `rotate(degrees)` | turns left, and stops after this angle |
| `draw.py` | `triangle(turtle, side)` | three sides, with a turn of 120 degrees after each side |

`theta` jumps from +180 to -180 degrees. So `rotate` adds small steps, and one line keeps each step
between -180 and 180. Remove this line, and the turtle spins at the second corner and never stops.

Try it: five sides and a turn of 144 degrees draw a star.

## Test without turtlesim

```bash
colcon test --packages-select simple_turtle && colcon test-result --verbose
```
