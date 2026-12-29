# robot_sensors_py

Course 2, modules "Sensors and State Estimation", "Laser Scanners" and "Computer Vision": reading the sensors of a TurtleBot3, and a camera color filter.

| Executable / launch | Lessons | What it shows |
|---|---|---|
| `odom_reader` | Encoders and Odometry; GPS and Odometry | `/odom`: x, y, yaw (from the quaternion), v and ω, once per second |
| `imu_reader` | The Inertial Measurement Unit | `/imu`: yaw, turn rate, acceleration (gravity on z) |
| `scan_info` | LiDAR and Point Clouds; Laser Scanners | `/scan` (sensor-data QoS): beam layout, valid beams, closest obstacle front/left/right/back |
| `color_filter` | cv_bridge and OpenCV; Color Filtering with HSV; Contours | `cv_bridge` + OpenCV: HSV mask, largest contour, center; publishes `/color_filter/mask` and `/color_filter/image` (`-p color:=red|green|blue`) |
| `launch/camera_world.launch.py` | Color Filtering with HSV | TurtleBot3 **Waffle** (camera) in an empty world facing a red and a green ball (`gui:=false` for no window) |

```bash
ros2 launch turtlebot3_gazebo turtlebot3_world.launch.py
ros2 run robot_sensors_py scan_info

ros2 launch robot_sensors_py camera_world.launch.py
ros2 run robot_sensors_py color_filter
ros2 run rqt_image_view rqt_image_view /color_filter/image
```

## Three kinds of laser values

`sensor_math.sector_text` keeps three cases apart (course review, finding 3):

| Sector content | Printed | Meaning |
|---|---|---|
| at least one valid range | `0.85 m` | the closest valid beam |
| no valid range, some `+inf` | `clear (> 3.5 m)` | by the LaserScan convention, +inf = no object within `range_max` |
| only NaN or out-of-limit values | `unknown` | no information: a controller must treat it as blocked, never as free |

## Measured on ROS 2 Jazzy (Gazebo Harmonic, 2026-11-03)

| Run | Result |
|---|---|
| `turtlebot3_world`, `ros2 topic hz /imu` | about 200 Hz |
| `odom_reader` while driving v = 0.1, ω = 0.3 | yaw grows about 17°/s; v = 0.10, ω = 0.30 reported |
| `imu_reader`, robot still / turning at 0.5 rad/s | acc z = 9.78–9.83 m/s²; turn rate 0.50 rad/s, yaw +29°/s |
| `scan_info` in `turtlebot3_world` (start pose) | 360 beams, 1° apart, 0.12–3.50 m; 318–322 valid; obstacles 0.55–1.5 m |
| `scan_info` in the empty world | 22 of 360 valid (the balls); other sectors `clear (> 3.5 m)` |
| `/camera/image_raw` (Waffle) | about 23 Hz headless, encoding rgb8 |
| `color_filter` red / green / blue | red ball at pixel (424, 510), r 186 px, "left"; green at (1378, 383), r 177 px, "right"; blue: "no blue object in view" |

Tests: `colcon test --packages-select robot_sensors_py` (quaternion, valid ranges, sectors including
the wrap-around back sector and clear/unknown, color mask on synthetic images, flake8).
