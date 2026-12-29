# simple_world

The code of the live coding video "Build Your Own Gazebo World" (course 2, unit TurtleBot3 Simulation).
The world file `worlds/my_world.sdf` has a sun, a floor, a wall, and a box that can fall.

```bash
ros2 launch simple_world world.launch.py                 # only the world
ros2 launch simple_world world.launch.py paused:=true    # the box waits in the air; press play
ros2 launch simple_world world.launch.py robot:=true     # with a TurtleBot3
```

| Part | What it is |
|---|---|
| `<collision>` | the shape that the robot can touch |
| `<visual>` | the shape that we see, with its color |
| `<static>true</static>` | the model never moves: the floor and the wall |
| `<inertial>` | the mass of the box, so it can fall and move |
| `<plugin>` | what Gazebo computes: the physics, the picture, the sensors |

Gazebo loads its standard plugins only when the world file has none. So as soon as we add `Sensors` for the laser,
we must write all of them.

Try it: add a second wall on the left side of the robot. Does `ros2 run simple_nearest nearest` see it?
