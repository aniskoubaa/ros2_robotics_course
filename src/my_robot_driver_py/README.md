# my_robot_driver_py

Course 2, project 2: **you write this driver.** The guide, with the data sheet of the robot, is
[labs/c2_project2_robot_driver.md](../../labs/c2_project2_robot_driver.md).

| File | You write |
|---|---|
| `my_robot_driver_py/protocol.py` | TODO 1-2: the lines of the motor board |
| `my_robot_driver_py/kinematics.py` | TODO 3-7: the mathematics |
| `config/robot.yaml` | TODO 8: the numbers of the robot |
| `launch/robot.launch.py` | TODO 9: start the driver |
| `my_robot_driver_py/driver.py` | TODO 10-15: the ROS 2 node |

```bash
./course check c2_project2        # TODO 1-8, without the robot
./course monitor c2_project2      # terminal 1: the simulated board and the acceptance test
ros2 launch my_robot_driver_py robot.launch.py     # terminal 2: your driver
```
