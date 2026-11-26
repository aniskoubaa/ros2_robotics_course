# ros2_robotics_course — turtle_motion_cpp/CMakeLists.txt
# Build rules of the C++ turtlesim motion nodes.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
cmake_minimum_required(VERSION 3.8)
project(turtle_motion_cpp)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(geometry_msgs REQUIRED)
find_package(turtlesim REQUIRED)

add_executable(mover_timed src/mover_timed.cpp)
target_link_libraries(mover_timed rclcpp::rclcpp ${geometry_msgs_TARGETS})

add_executable(go_to_goal src/go_to_goal.cpp)
target_include_directories(go_to_goal PRIVATE include)
target_link_libraries(go_to_goal rclcpp::rclcpp ${geometry_msgs_TARGETS} ${turtlesim_TARGETS})

install(TARGETS mover_timed go_to_goal DESTINATION lib/${PROJECT_NAME})

if(BUILD_TESTING)
  find_package(ament_cmake_gtest REQUIRED)
  ament_add_gtest(test_go_to_goal_math test/test_go_to_goal_math.cpp)
  target_include_directories(test_go_to_goal_math PRIVATE include)
endif()

ament_package()
