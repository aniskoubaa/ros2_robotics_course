# Course 1 lab: Talking Nodes

**Course:** ROS 2 Foundations · **After:** modules 8, 9 and 10 · **Time:** about 2 hours

You build a small sensor system: a **sensor node** publishes temperature readings with the
custom message `IoTSensor`, a **statistics node** listens, counts, raises an alarm when the
room is too hot, and answers a **service** that reports what it has seen. One **launch file**
starts both nodes and sets the alarm limit.

```
 lab_sensor ──/lab/readings (IoTSensor, 2 Hz)──▶ lab_stats ◀──/lab/stats (SensorStats)── you
```

| You apply | From lesson |
|---|---|
| A publisher with a timer, a custom message | 8a, 8g, 8h |
| A subscriber and its callback | 8b |
| A service server and its response | 9c, 9e |
| A parameter read by a node | 7e |
| A launch file that sets a parameter | 10a |

## 0. Before you start

- ROS 2 Jazzy and the course workspace are installed and built (`~/ros2_ws`, see the
  repository README). Every terminal has sourced `~/ros2_ws/install/setup.bash`.
- Check that the message and the service exist:

```bash
ros2 interface show course_interfaces/msg/IoTSensor
ros2 interface show course_interfaces/srv/SensorStats
```

## 1. The files

| File | What you do |
|---|---|
| `src/course_labs/course_labs/c1_lab1_sensor.py` | **TODO 1**: `make_reading()` |
| `src/course_labs/course_labs/c1_lab1_stats.py` | **TODO 2**: `update_stats()`, **TODO 3**: `fill_response()` |
| `labs/launch/c1_lab1.launch.py` | **TODO 4**: add the statistics node with `limit = 25.0` |
| `labs/tests/test_c1_lab1.py` | the checks; do not edit |
| `labs/submission/c1_lab1/REPORT.md` | your report |

The workspace is built with `--symlink-install`, so you do **not** need to rebuild after you
edit a Python file: the next `ros2 run` uses your new code.

## 2. TODO 1: build one reading (sensor node)

`make_reading(t)` returns an `IoTSensor` message for the time `t` in seconds. Fill every field:
`id = SENSOR_ID`, `name = SENSOR_NAME`, `temperature = temperature_at(t)`,
`humidity = HUMIDITY`, `position.x = LATITUDE`, `position.y = LONGITUDE`, `position.z = 0.0`.
`temperature_at(t)` is given: the room warms and cools between 16 and 28 °C, one cycle every
20 seconds.

Check it without any other node:

```bash
cd ~/ros2_ws/src/ros2_robotics_course
python3 -m pytest labs/tests/test_c1_lab1.py -k todo1 -v
```

Then run the node and look at the topic:

```bash
ros2 run course_labs c1_lab1_sensor                 # terminal 1
ros2 topic echo /lab/readings --once                # terminal 2
ros2 topic hz /lab/readings                          # expect about 2.0
```

**Predict first:** what is the highest temperature you can ever see on the topic? Write your
answer in the report before you look.

## 3. TODO 2 and TODO 3: statistics (subscriber + service)

The statistics are a plain dictionary: `count`, `total`, `max` (None before the first reading)
and `alarms`.

- **TODO 2** `update_stats(stats, temperature, limit)`: add one reading. `alarms` goes up only
  when the temperature is **strictly above** the limit.
- **TODO 3** `fill_response(stats, response)`: copy the numbers into the `SensorStats`
  response. The mean is `total / count`. With no reading yet, send `0.0` for the mean and the
  maximum: never divide by zero, never send `None`.

```bash
python3 -m pytest labs/tests/test_c1_lab1.py -k "todo2 or todo3" -v
ros2 run course_labs c1_lab1_sensor                                   # terminal 1
ros2 run course_labs c1_lab1_stats --ros-args -p limit:=25.0          # terminal 2
ros2 service call /lab/stats course_interfaces/srv/SensorStats       # terminal 3
```

You should see `ALARM` warnings in terminal 2 when the room is above 25 °C, and the service
answer grows each time you call it.

## 4. TODO 4: one launch file

Complete `labs/launch/c1_lab1.launch.py`: add a `Node` for the executable `c1_lab1_stats` of
the package `course_labs`, named `lab_stats`, with `output='screen'` and the parameter
`limit = 25.0`. A launch file is started from its path:

```bash
cd ~/ros2_ws/src/ros2_robotics_course
ros2 launch labs/launch/c1_lab1.launch.py
```

## 5. Check and measure

```bash
cd ~/ros2_ws/src/ros2_robotics_course
python3 -m pytest labs/tests/test_c1_lab1.py -v     # all 10 checks must pass
ros2 launch labs/launch/c1_lab1.launch.py            # terminal 1
ros2 run course_labs c1_lab1_monitor                 # terminal 2, takes 15 s
```

(With the course helper: `./course check c1_lab1` and `./course monitor c1_lab1`.)

The monitor listens for 15 seconds, calls the service, reads the parameter of `lab_stats`,
prints one `PASS`/`FAIL` line per check, and writes them to
`labs/submission/c1_lab1/monitor.txt`.

**You are done when** the 10 offline checks pass **and** the monitor prints
`RESULT: 10 checks, 0 failed`.

## 6. Troubleshooting

| You see | Why, and the fix |
|---|---|
| `NotImplementedError: TODO 1` | The function still has the starter line `raise NotImplementedError`. Replace it with your code. |
| `Package 'course_labs' not found` | This terminal has not sourced the workspace: `source ~/ros2_ws/install/setup.bash`. |
| `ros2 topic hz` prints nothing | The sensor node is not running, or it crashed: look at its terminal. |
| The service call waits forever | `lab_stats` is not running, or it runs with another `ROS_DOMAIN_ID` than your terminal. |
| `limit = None` in the monitor | The launch file does not start `lab_stats`, or the node has another name. |
| `alarms raised above 25.0 C: 0` | The monitor ran right after a cool period; run it again, or check the `>` in TODO 2. |

## 7. Report

Fill `labs/submission/c1_lab1/REPORT.md` and keep `monitor.txt` next to it.
