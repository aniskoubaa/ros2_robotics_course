# ros2_robotics_course — course_interfaces/CMakeLists.txt
# Builds the custom message and service types of the course.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
cmake_minimum_required(VERSION 3.8)
project(course_interfaces)

find_package(ament_cmake REQUIRED)
find_package(geometry_msgs REQUIRED)
find_package(rosidl_default_generators REQUIRED)

# Every .msg and .srv file is listed here; rosidl generates the Python
# and C++ code for them.
rosidl_generate_interfaces(${PROJECT_NAME}
  "msg/IoTSensor.msg"
  "srv/AddTwoInts.srv"
  "srv/AddThreeInts.srv"
  "srv/RectangleArea.srv"
  "srv/SensorStats.srv"
  DEPENDENCIES geometry_msgs  # IoTSensor uses geometry_msgs/Point
)

if(BUILD_TESTING)
  find_package(ament_lint_auto REQUIRED)
  # Interface files only: no source code for the copyright or cpplint checks.
  set(ament_cmake_copyright_FOUND TRUE)
  set(ament_cmake_cpplint_FOUND TRUE)
  ament_lint_auto_find_test_dependencies()
endif()

ament_package()
