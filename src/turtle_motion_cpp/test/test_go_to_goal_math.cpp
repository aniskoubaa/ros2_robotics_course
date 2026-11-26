// ros2_robotics_course — turtle_motion_cpp/test/test_go_to_goal_math.cpp
// Unit tests of the C++ go_to_goal controller math.
// Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#include <gtest/gtest.h>

#include <cmath>

#include "turtle_motion_cpp/go_to_goal_math.hpp"

using turtle_motion_cpp::go_to_goal_command;
using turtle_motion_cpp::normalize_angle;

TEST(GoToGoal, StraightAhead)
{
  auto c = go_to_goal_command(0.0, 0.0, 0.0, 3.0, 4.0, 1.0, 4.0);
  EXPECT_DOUBLE_EQ(c.distance, 5.0);
  EXPECT_DOUBLE_EQ(c.linear, 5.0);
}

TEST(GoToGoal, HeadingErrorIsWrapped)
{
  // facing 170 deg, goal at about -170 deg: turn +20 deg, not -340 deg
  double err = normalize_angle((-170.0 - 170.0) * M_PI / 180.0);
  EXPECT_NEAR(err * 180.0 / M_PI, 20.0, 1e-9);
}
