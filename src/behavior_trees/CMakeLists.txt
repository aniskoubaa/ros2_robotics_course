# ros2_robotics_course — behavior_trees/CMakeLists.txt
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
cmake_minimum_required(VERSION 3.8)
project(behavior_trees NONE)

find_package(ament_cmake REQUIRED)

install(DIRECTORY behavior_trees launch DESTINATION share/${PROJECT_NAME})

if(BUILD_TESTING)
  find_package(ament_cmake_pytest REQUIRED)
  ament_add_pytest_test(test_trees test/test_trees.py)
endif()

ament_package()
