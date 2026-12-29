# simple_turtle: move and rotate with small functions

The code of the live coding videos "Write a Turtle Mover" and "Clean the Floor in Lanes" (course 2,
unit Moving the Turtle). The turtle drives a distance, turns an angle, and draws a triangle. It never counts the time: it
measures its pose.

```bash
ros2 run turtlesim turtlesim_node    # terminal 1
ros2 run simple_turtle draw          # terminal 2: the triangle
ros2 run simple_turtle clean         # terminal 2: clean the floor (about 3.5 minutes)
```

| File | Function | Job |
|---|---|---|
| `mover.py` | `new_pose()` | waits for a new pose, and returns it |
| `mover.py` | `send(forward, turn)` | sends one velocity |
| `mover.py` | `stop()` | sends zero until the turtle stands still |
| `mover.py` | `move(distance)` | drives forward, and stops after this distance in meters |
| `mover.py` | `rotate(degrees, speed=0.5)` | turns left, or right with a negative speed, and stops after this angle |
| `draw.py` | `triangle(turtle, side)` | three sides, with a turn of 120 degrees after each side |
| `clean.py` | `to_corner(turtle)` | drives to the corner (1, 1), and looks to the right |
| `clean.py` | `next_lane(turtle, width, speed)` | turns, drives to the next lane, and turns again |
| `clean.py` | `brush(turtle, width)` | paints white, with this width in meters |
| `clean.py` | `clean(turtle, lanes, width)` | drives the lanes, with left turns and right turns, one after the other |

The first video ends with `rotate(degrees)`, only to the left. The second video adds the speed and
`abs(step)`. The triangle works as before.

`theta` jumps from +180 to -180 degrees. So `rotate` adds small steps, and one line keeps each step
between -180 and 180. Remove this line, and the turtle spins at the second corner and never stops.

The brush is 1 meter wide. With `clean(turtle, 7, 1.5)`, stripes of the floor stay dirty. With 0.9,
the lanes overlap a little, because the turns are not perfect.

Try it: five sides and a turn of 144 degrees draw a star.

## Test without turtlesim

```bash
colcon test --packages-select simple_turtle && colcon test-result --verbose
```
