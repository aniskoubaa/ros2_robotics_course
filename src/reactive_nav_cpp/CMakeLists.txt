# ros2_robotics_course — reactive_nav_cpp/CMakeLists.txt
# Course 2, module "Reactive Obstacle Avoidance": the obstacle avoider in C++.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
cmake_minimum_required(VERSION 3.8)
project(reactive_nav_cpp)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(sensor_msgs REQUIRED)
find_package(geometry_msgs REQUIRED)

add_executable(obstacle_avoider src/obstacle_avoider.cpp)
target_include_directories(obstacle_avoider PUBLIC
  $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>
  $<INSTALL_INTERFACE:include>)
target_compile_features(obstacle_avoider PUBLIC cxx_std_17)
ament_target_dependencies(obstacle_avoider rclcpp sensor_msgs geometry_msgs)

install(TARGETS obstacle_avoider DESTINATION lib/${PROJECT_NAME})
install(DIRECTORY include/ DESTINATION include)

if(BUILD_TESTING)
  find_package(ament_cmake_gtest REQUIRED)
  ament_add_gtest(test_avoid_logic test/test_avoid_logic.cpp)
  target_include_directories(test_avoid_logic PUBLIC include)
endif()

ament_package()
