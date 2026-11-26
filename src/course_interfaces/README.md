# course_interfaces — the custom messages and services of the course

| File | Fields | Used in |
|---|---|---|
| `msg/IoTSensor.msg` | `int8 id`, `string name`, `float32 temperature`, `float32 humidity`, `geometry_msgs/Point position` | C1 7f–7h, course 1 lab |
| `srv/AddTwoInts.srv` | `int64 a, b` → `int64 sum` | C1 8c–8g |
| `srv/AddThreeInts.srv` | `int64 a, b, c` → `int64 sum` | C1 8c exercise |
| `srv/RectangleArea.srv` | `float64 width, length` → `float64 area` | C1 8g do it yourself |
| `srv/SensorStats.srv` | (empty) → `int32 count`, `float32 mean_temperature`, `float32 max_temperature`, `int32 alarms` | course 1 lab |

A message file name must be CamelCase (`IoTSensor.msg`, not `IoT_Sensor.msg`). After
`colcon build`, check a type with `ros2 interface show course_interfaces/msg/IoTSensor`.
