# Module exercises

Short exercises that go with the module lab sheets of course 3. Each folder holds the starter
files; the sheet says which TODO to fill and how to check it.

| Folder | Module | Sheet (in the course) |
|---|---|---|
| `c3_m3_differential_drive_robot/` | 3 · Differential drive robot | finish the riotu URDF: right wheel, camera, LiDAR |
| `c3_m4_plugins_and_xacro/` | 4 · Plugins and Xacro | fix the drive plugin numbers and the LiDAR bridge |
| `c3_m7_path_planning/` | 7 · Path planning | Manhattan distance, the BFS queue step, the A* tie rule |

Copy a folder before you edit it, so `git pull` can still update the repository:

```bash
mkdir -p ~/lab3 && cp ~/ros2_ws/src/ros2_robotics_course/labs/exercises/c3_m3_differential_drive_robot/* ~/lab3/
```
