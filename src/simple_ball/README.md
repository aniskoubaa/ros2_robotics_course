# simple_ball

The code of two live coding videos of course 2, unit Computer Vision: "Find the Red Ball" and "Follow the Ball".

```bash
ros2 launch robot_sensors_py camera_world.launch.py          # terminal 1: the TurtleBot3 Waffle, with a camera
ros2 run rqt_image_view rqt_image_view /result               # terminal 2: the picture of our node
ros2 run simple_ball find                                    # terminal 3: a circle around the red ball
ros2 run simple_ball follow                                  # or: the robot turns to the ball
```

| File | Function | What it does |
|---|---|---|
| `find_ball.py` | `red_mask(frame)` | red pixels become white; red needs two ranges, because its hue is at both ends |
| `find_ball.py` | `largest_blob(mask)` | x, y and the radius of the largest white region |
| `find_ball.py` | `draw(frame, ball)` | a yellow circle around the ball |
| `follow_ball.py` | `error_from_center(x, width)` | 1 on the left, 0 in the middle, -1 on the right |
| `follow_ball.py` | `turn_speed(error)` | a large error gives a fast turn |
