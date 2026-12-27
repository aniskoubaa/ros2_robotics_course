# simple_robot: write your first robot

Hands-on of the unit Robot Dynamics. You write a robot in one URDF file, you look at it in RViz, and you drive it
in Gazebo. The result is `urdf/simple_robot.urdf`: a body, two wheels, and a caster.

## Prepare

```bash
cd ~/ros2_ws
colcon build --packages-select simple_robot && source install/setup.bash
mkdir -p ~/my_robot && cd ~/my_robot
```

Now write `my_robot.urdf` in this folder, one step at a time. Look at the result after each step.

| Step | What you write | Numbers |
|---|---|---|
| 1 | `base_link`, a box | 0.40 x 0.30 x 0.10 m, center at x = 0.10, z = 0.05 |
| 2 | `wheel_left`, a cylinder, and a `continuous` joint | radius 0.05, length 0.04, at y = 0.18, turned by 1.5708 around x |
| 3 | `wheel_right`, and `caster`, a ball with a `fixed` joint | wheel at y = -0.18; ball radius 0.03, at x = 0.25, z = -0.02 |
| 4 | `collision` and `inertial` for each link | body 5 kg, wheels 0.5 kg, caster 0.1 kg |
| 5 | the drive plugin | wheel radius 0.05, wheel separation 0.36 |

## Look and drive

```bash
check_urdf my_robot.urdf
ros2 launch simple_robot view.launch.py model:=my_robot.urdf
ros2 launch simple_robot gazebo.launch.py model:=my_robot.urdf
```

In a second terminal, drive forward with 0.2 m/s (Ctrl-C to stop the command; the robot keeps the last speed):

```bash
ros2 topic pub -r 10 /cmd_vel geometry_msgs/msg/TwistStamped "{twist: {linear: {x: 0.2}}}"
```

## Your turn

1. Make the body longer: 0.60 m. Which numbers must change?
2. Put the wheels at y = 0.25 and y = -0.25. Forget the plugin, and drive a circle. Is `/odom` correct?
3. Write 50 kg for the body, and compute the new inertia.
