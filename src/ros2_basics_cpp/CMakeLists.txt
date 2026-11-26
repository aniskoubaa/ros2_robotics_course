# ros2_robotics_course — ros2_basics_cpp/CMakeLists.txt
# Builds the C++ nodes of course 1 (lessons 7d-7e and 8g).
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
cmake_minimum_required(VERSION 3.8)
project(ros2_basics_cpp)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

# 1. Find the packages we use.
find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(std_msgs REQUIRED)
find_package(course_interfaces REQUIRED)

# 2. One executable per node, linked to the packages it uses.
add_executable(hello_world src/hello_world.cpp)

add_executable(talker src/talker.cpp)
ament_target_dependencies(talker rclcpp std_msgs)

add_executable(listener src/listener.cpp)
ament_target_dependencies(listener rclcpp std_msgs)

add_executable(add_two_ints_server src/add_two_ints_server.cpp)
ament_target_dependencies(add_two_ints_server rclcpp course_interfaces)

add_executable(add_two_ints_client src/add_two_ints_client.cpp)
ament_target_dependencies(add_two_ints_client rclcpp course_interfaces)

add_executable(iot_subscriber src/iot_subscriber.cpp)
ament_target_dependencies(iot_subscriber rclcpp course_interfaces)

# 3. Install them where `ros2 run ros2_basics_cpp <name>` looks.
install(TARGETS
  hello_world
  talker
  listener
  add_two_ints_server
  add_two_ints_client
  iot_subscriber
  DESTINATION lib/${PROJECT_NAME})

if(BUILD_TESTING)
  find_package(ament_lint_auto REQUIRED)
  # The course licence is not one ament_copyright knows, and the line layout
  # follows the slides, so the copyright, cpplint and uncrustify checks are
  # skipped; cppcheck, lint_cmake and xmllint still run.
  set(ament_cmake_copyright_FOUND TRUE)
  set(ament_cmake_cpplint_FOUND TRUE)
  set(ament_cmake_uncrustify_FOUND TRUE)
  ament_lint_auto_find_test_dependencies()
endif()

ament_package()
