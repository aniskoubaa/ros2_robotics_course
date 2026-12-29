# simple_bag

The code of the live coding video "Record Once, Test Many Times" (course 2, unit Laser Scanners).
The robot drives one time. We record it, and we test our node with the recording, without the robot.

```bash
ros2 bag record -o drive --topics /scan /tf /tf_static /robot_description   # drive the robot, then Ctrl+C
ros2 bag info drive
```

Now close the simulator. The recording is enough:

```bash
ros2 run simple_bag smallest          # terminal 1: the node waits for scans
ros2 bag play drive --clock           # terminal 2: the same scans again
```

`smallest` prints the nearest distance now, and the smallest distance of the whole drive. It uses `nearest_beam` of the
package `simple_nearest`. Start the node first, then the bag, so it gets all scans. With the same bag, the answer is
the same each time. In RViz, set `use_sim_time` to true, because the bag sends its own time on `/clock`.

Try it: `ros2 bag play drive --clock --rate 3`. Is the answer still the same?
