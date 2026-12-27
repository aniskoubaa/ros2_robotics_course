# ros2_robotics_course: simple_robot/CMakeLists.txt
# This package has only files to install: the robot, the launch files, and the world.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
cmake_minimum_required(VERSION 3.8)
project(simple_robot)

find_package(ament_cmake REQUIRED)

install(DIRECTORY config launch urdf worlds DESTINATION share/${PROJECT_NAME})

if(BUILD_TESTING)
  find_package(ament_cmake_pytest REQUIRED)
  ament_add_pytest_test(test_urdf test/test_urdf.py)
endif()

ament_package()
