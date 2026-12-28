# ros2_robotics_course: simple_robot_control/CMakeLists.txt
# This package has only files to install: the robot, the controllers, and the launch file.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
cmake_minimum_required(VERSION 3.8)
project(simple_robot_control)

find_package(ament_cmake REQUIRED)

install(DIRECTORY config launch urdf DESTINATION share/${PROJECT_NAME})

if(BUILD_TESTING)
  find_package(ament_cmake_pytest REQUIRED)
  ament_add_pytest_test(test_robot test/test_robot.py)
endif()

ament_package()
