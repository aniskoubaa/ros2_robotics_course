# ros2_robotics_course — riotu_description/CMakeLists.txt
# The riotu robot: URDF, Xacro, Gazebo Harmonic world, bridge, RViz, launch files.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
cmake_minimum_required(VERSION 3.8)
project(riotu_description)

find_package(ament_cmake REQUIRED)
find_package(ament_cmake_python REQUIRED)

# The Python module (model_check) and the two command-line tools.
ament_python_install_package(${PROJECT_NAME})
install(PROGRAMS scripts/check_model scripts/wave_joints
  DESTINATION lib/${PROJECT_NAME})

# Robot files, used by the launch files through the package share folder.
install(DIRECTORY urdf meshes launch config worlds rviz
  DESTINATION share/${PROJECT_NAME})

if(BUILD_TESTING)
  find_package(ament_cmake_pytest REQUIRED)
  ament_add_pytest_test(test_model test/test_model.py TIMEOUT 120)
endif()

ament_package()
