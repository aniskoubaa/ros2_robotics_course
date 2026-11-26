# ros2_basics_py — ROS 2 Foundations in Python (course 1, modules 6–10)

| Executable | What it shows | Lesson |
|---|---|---|
| `hello_world` | the smallest executable of a package | 6d |
| `talker` / `listener` | publisher with a timer, subscriber with a callback, topic `topic` (`std_msgs/String`, 2 Hz) | 8a–8c |
| `param_talker` | parameters: `greeting` (read every tick, live change), `period` (read-only, 0.1–5.0 s) | 7e |
| `iot_publisher` / `iot_subscriber` | custom message `course_interfaces/msg/IoTSensor` on `iot_topic`, 1 Hz | 8f–8h |
| `add_two_ints_server` | service server `add_two_ints` (`course_interfaces/srv/AddTwoInts`) | 9e |
| `add_two_ints_client A B` | client with `call_async` + `spin_until_future_complete` | 9e–9f |
| `add_two_ints_loop_client A B` | client that checks `future.done()` in its own loop | 9e |
| `rectangle_server` / `rectangle_client W L` | do-it-yourself service `rectangle_area`; a negative side returns `-1.0` | 9g |

Launch files: `talker_listener.launch.{py,xml,yaml}`, `param_talker.launch.py`
(loads `config/param_talker.yaml`), `system.launch.py` (turtlesim `sim` with
`background_r` from a launch argument, talker/listener remapped `topic → chatter`, the
AddTwoInts server).

```bash
ros2 run ros2_basics_py talker                    # terminal 1
ros2 run ros2_basics_py listener                  # terminal 2
ros2 launch ros2_basics_py system.launch.py background_r:=200
```

**Verified on ROS 2 Jazzy, Ubuntu 24.04 (2026-11-03):** `colcon test` 9/9 pytest (unit tests
of every callback, flake8); smoke run of every executable and launch file, 33 checks, run
twice: talker rate measured 2.000 Hz; Python⇄C++ talk both ways; IoT message
fields with `position.x = 24.658985` kept (the slide's double `x` fixed); `3 + 6 = 9`,
`10 + -4 = 6`; Python client ⇄ C++ server both ways; `param set period` refused (read-only);
launch argument `background_r:=200` reaches turtlesim; no `/topic` after the remap.
Ctrl-C stops every node without a traceback, including a client still waiting for its server.

Linters: `ament_flake8` only. The ament copyright check does not know the course licence
(CC BY-NC-SA 4.0), and pep257 asks for a docstring on every method, which the lecture style
does not use.
