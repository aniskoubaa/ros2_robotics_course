// ros2_robotics_course — reactive_nav_cpp/test/test_avoid_logic.cpp
// The C++ rules give the same answers as the Python ones (review's four cases, hysteresis).
// Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.

#include <gtest/gtest.h>

#include <cmath>
#include <vector>

#include "reactive_nav_cpp/avoid_logic.hpp"

using namespace reactive_nav_cpp;

static SectorReport front_of(float value)
{
  std::vector<float> ranges(360, value);
  return sector_report(ranges, 0.0, 2.0 * M_PI / 360, 0.12, 3.5, FRONT);
}

static SectorReport known(double nearest)
{
  SectorReport r;
  r.nearest = nearest;
  r.n_valid = 41;
  return r;
}

TEST(Sectors, ReviewFourCases)
{
  EXPECT_EQ(front_of(NAN).status(STOP_DIST), Status::UNKNOWN);       // laser covered
  EXPECT_EQ(front_of(0.01f).status(STOP_DIST), Status::UNKNOWN);     // below range_min
  EXPECT_EQ(front_of(INFINITY).status(STOP_DIST), Status::CLEAR);    // no return
  EXPECT_EQ(front_of(0.30f).status(STOP_DIST), Status::BLOCKED);     // a real obstacle
}

TEST(Sectors, FrontHas41Beams)
{
  auto f = front_of(1.0f);
  EXPECT_EQ(f.n_valid, 41);
  EXPECT_DOUBLE_EQ(f.nearest, 1.0);
}

TEST(Avoider, Hysteresis)
{
  Avoider a;
  SectorReport open = known(2.0);
  a.step(known(0.49), open, open);
  EXPECT_EQ(a.state, Avoider::State::TURN);
  a.step(known(0.60), open, open);                  // between the thresholds: keep turning
  EXPECT_EQ(a.state, Avoider::State::TURN);
  auto cmd = a.step(known(0.71), open, open);
  EXPECT_EQ(a.state, Avoider::State::FORWARD);
  EXPECT_DOUBLE_EQ(cmd.v, FORWARD_SPEED);
}

TEST(Avoider, UnknownFrontStops)
{
  Avoider a;
  SectorReport blind;
  blind.n_invalid = 41;
  auto cmd = a.step(blind, known(2.0), known(2.0));
  EXPECT_EQ(cmd.v, 0.0);
  EXPECT_EQ(cmd.omega, 0.0);
  EXPECT_EQ(cmd.reason.rfind("UNKNOWN", 0), 0u);
}

TEST(Avoider, TurnsTowardTheMoreOpenSide)
{
  Avoider a;
  auto cmd = a.step(known(0.4), known(0.5), known(1.5));   // right is more open
  EXPECT_LT(cmd.omega, 0.0);
}
