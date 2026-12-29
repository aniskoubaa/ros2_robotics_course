// ros2_robotics_course — turtle_motion_cpp/go_to_goal_math.hpp
// Lesson "Turtlesim Motion in C++":
// The two P controllers of go_to_goal, without ROS (so they can be unit tested).
// Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#pragma once

#include <cmath>

namespace turtle_motion_cpp
{

// Wrap an angle into [-pi, pi], so the robot always turns the short way.
inline double normalize_angle(double angle)
{
  return std::atan2(std::sin(angle), std::cos(angle));
}

struct Command
{
  double linear;       // m/s
  double angular;      // rad/s
  double distance;     // m, distance error
};

// linear = k_linear * distance;  angular = k_angular * heading error
inline Command go_to_goal_command(
  double x, double y, double theta, double goal_x, double goal_y,
  double k_linear, double k_angular)
{
  Command c;
  c.distance = std::hypot(goal_x - x, goal_y - y);
  double desired_angle = std::atan2(goal_y - y, goal_x - x);
  c.linear = k_linear * c.distance;
  c.angular = k_angular * normalize_angle(desired_angle - theta);
  return c;
}

}  // namespace turtle_motion_cpp
