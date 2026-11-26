# ros2_robotics_course — course_interfaces/msg/IoTSensor.msg
# One reading of an IoT temperature and humidity sensor (course 1, lessons 7f-7h).
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
# A message file name must be CamelCase: IoTSensor.msg, not IoT_Sensor.msg.
int8 id
string name
float32 temperature
float32 humidity
geometry_msgs/Point position
