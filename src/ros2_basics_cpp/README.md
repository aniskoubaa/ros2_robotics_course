# ros2_basics_cpp — ROS 2 Foundations in C++ (course 1, optional C++ track)

| Executable | What it shows | Lesson |
|---|---|---|
| `hello_world` | a C++ executable built by colcon | 6d |
| `talker` / `listener` | the same topic and type as the Python pair (`topic`, `std_msgs/String`, 2 Hz) | 8d–8e |
| `add_two_ints_server` / `add_two_ints_client X Y` | the AddTwoInts service in C++ | 9g |
| `iot_subscriber` | a C++ node reading the custom `IoTSensor` message | 8g–8h |

Every C++ node talks to its Python twin: the topic name and the message type are all that
must match. **Verified on Jazzy (2026-11-03):** C++ talker → Python listener, Python talker →
C++ listener, C++ client → Python server (`2 + 5 = 7`), Python client → C++ server (`4 + 4 = 8`),
C++ `iot_subscriber` prints the fields published by the Python `iot_publisher`.
`colcon test`: cppcheck, lint_cmake, xmllint pass (copyright, cpplint and uncrustify are off,
see CMakeLists.txt).
