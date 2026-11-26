# Troubleshooting

Each row is a problem we met while building and testing this course on ROS 2 Jazzy.

| What you see | Why | Fix |
|---|---|---|
| `ros2: command not found` | ROS 2 is not sourced in this terminal | `source /opt/ros/jazzy/setup.bash`, or run `./install.sh` once to add it to `~/.bashrc` |
| `Package 'ros2_basics_py' not found` | the workspace is not built or not sourced | `cd ~/ros2_ws && colcon build --symlink-install && source install/setup.bash` |
| `colcon build` fails in `rosidl` with a Python error, or `No module named 'catkin_pkg'` / `'em'` | conda (Anaconda) is active and replaced the system Python | `conda deactivate` (and `conda config --set auto_activate_base false`), open a new terminal, build again |
| `ros2 topic list` misses topics that exist | the ROS 2 daemon (a background cache) just started, or is stale | wait 2 seconds and run it again; or `ros2 daemon stop` then run it again |
| `ros2 topic echo /scan` prints nothing | the laser publishes "best effort"; older tools ask for "reliable" | `ros2 topic echo /scan --qos-reliability best_effort`; in code use `qos_profile_sensor_data` |
| The TurtleBot3 does not move with your `Twist` | on Jazzy the TurtleBot3 `/cmd_vel` is `TwistStamped` | publish `geometry_msgs/msg/TwistStamped` (turtlesim still uses `Twist`) |
| The robot keeps driving after you stop your program | Gazebo keeps the last velocity command | our nodes send a stop on Ctrl-C; by hand: `ros2 topic pub --once /cmd_vel geometry_msgs/msg/TwistStamped "{}"` |
| The Gazebo window is black or empty | Wayland session, or the wrong graphics card | `./course sim ...` sets X11 and the NVIDIA card for you; or log in with "Ubuntu on Xorg"; on a weak PC use `nogui` |
| Gazebo is very slow | software rendering in a VM or WSL | add `nogui`; close the browser; give the VM more cores and 3D acceleration |
| Nav2 never accepts a goal; the log says the planner failed to start | the initial pose was not given within about a minute of starting Nav2 | give the initial pose first (`ros2 run nav2_goals_py set_initial_pose`, or "2D Pose Estimate" in RViz), then the goal; restart Nav2 if it timed out |
| Nav2 goal ABORTED at once | the goal is inside a wall or outside the map | pick a free cell; check the map and the robot's position in RViz first |
| Your robot drives your neighbour's robot in the lab room | ROS 2 traffic goes to the whole network | `course_env.sh` sets `ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST`; or use a different `ROS_DOMAIN_ID` |
| `./course check` says `ModuleNotFoundError` | you renamed or moved a lab file | keep the file names of the starter; the checks import them by name |
| A node prints a traceback when you press Ctrl-C | the node was stopped in the middle of a callback | harmless; our nodes catch Ctrl-C and stop the robot first |
| `ros2 doctor` prints many "package not latest" warnings | your apt packages are older than the newest release | `sudo apt update && sudo apt upgrade` |
