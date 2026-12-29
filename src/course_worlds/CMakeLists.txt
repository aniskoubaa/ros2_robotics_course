# ros2_robotics_course — course_worlds/CMakeLists.txt
# Worlds, launch files and RViz/Gazebo layouts of course 2, from TurtleBot3 to the Bug algorithms.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
cmake_minimum_required(VERSION 3.8)
project(course_worlds)

find_package(ament_cmake REQUIRED)

install(DIRECTORY worlds launch rviz config
  DESTINATION share/${PROJECT_NAME})

if(BUILD_TESTING)
  find_package(ament_cmake_pytest REQUIRED)
  ament_add_pytest_test(test_worlds test/test_worlds.py)
endif()

ament_package()
