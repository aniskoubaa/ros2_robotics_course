// ros2_robotics_course — reactive_nav_cpp/avoid_logic.hpp
// The obstacle avoider's rules in C++: scan sectors and the two-state decision.
// Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
//
// Course 2, lesson "Obstacle Avoidance on TurtleBot3":
// The same rules as reactive_nav_py (scan_sectors.py and
// avoid_logic.py), line for line, so you can compare the two languages.
// No ROS include: the rules are tested with gtest, without a robot.
//
//   One range:  VALID (range_min..range_max), NO_RETURN (+inf), INVALID (the rest)
//   One sector: UNKNOWN if fewer than half its beams are VALID or NO_RETURN,
//               else CLEAR or BLOCKED by its nearest VALID range.
//   Decision:   FORWARD -> TURN below 0.50 m, TURN -> FORWARD above 0.70 m,
//               front UNKNOWN -> stop (no evidence, no motion).

#ifndef REACTIVE_NAV_CPP__AVOID_LOGIC_HPP_
#define REACTIVE_NAV_CPP__AVOID_LOGIC_HPP_

#include <cmath>
#include <cstdio>
#include <limits>
#include <string>
#include <vector>

namespace reactive_nav_cpp
{

constexpr double STOP_DIST = 0.50;      // m: closer ahead -> start turning
constexpr double CLEAR_DIST = 0.70;     // m: farther ahead -> drive again
constexpr double FORWARD_SPEED = 0.15;  // m/s (burger maximum: 0.22)
constexpr double TURN_SPEED = 0.8;      // rad/s
constexpr double MIN_KNOWN_FRACTION = 0.5;
constexpr double INF = std::numeric_limits<double>::infinity();

enum class Beam { VALID, NO_RETURN, INVALID };
enum class Status { CLEAR, BLOCKED, UNKNOWN };

// Sectors in degrees, 0 = ahead, + = left.
struct Sector { double from_deg; double to_deg; };
constexpr Sector FRONT{-20.0, 20.0};
constexpr Sector LEFT{20.0, 60.0};
constexpr Sector RIGHT{-60.0, -20.0};

inline Beam classify_range(double r, double range_min, double range_max)
{
  if (std::isnan(r)) {return Beam::INVALID;}
  if (r == INF) {return Beam::NO_RETURN;}
  if (range_min <= r && r <= range_max) {return Beam::VALID;}
  return Beam::INVALID;  // -inf, too close, too far
}

inline double beam_angle_deg(double angle_min, double angle_increment, std::size_t i)
{
  double a = (angle_min + i * angle_increment) * 180.0 / M_PI;
  return std::fmod(std::fmod(a + 180.0, 360.0) + 360.0, 360.0) - 180.0;
}

// What one sector of one scan says, with the evidence behind it.
struct SectorReport
{
  double nearest = INF;   // nearest VALID range; inf if there is none
  int n_valid = 0;
  int n_no_return = 0;
  int n_invalid = 0;

  bool known() const
  {
    int total = n_valid + n_no_return + n_invalid;
    return total > 0 && (n_valid + n_no_return) >= MIN_KNOWN_FRACTION * total;
  }

  Status status(double threshold) const
  {
    if (!known()) {return Status::UNKNOWN;}
    return nearest > threshold ? Status::CLEAR : Status::BLOCKED;
  }

  std::string describe() const
  {
    char buf[96];
    std::snprintf(buf, sizeof(buf), "nearest %.2f m, %d valid, %d no-return, %d invalid",
      nearest, n_valid, n_no_return, n_invalid);
    return buf;
  }
};

inline SectorReport sector_report(
  const std::vector<float> & ranges, double angle_min, double angle_increment,
  double range_min, double range_max, Sector s)
{
  SectorReport rep;
  for (std::size_t i = 0; i < ranges.size(); ++i) {
    double a = beam_angle_deg(angle_min, angle_increment, i);
    if (a < s.from_deg || a > s.to_deg) {continue;}
    Beam kind = classify_range(ranges[i], range_min, range_max);
    if (kind == Beam::VALID) {
      rep.n_valid++;
      rep.nearest = std::min(rep.nearest, static_cast<double>(ranges[i]));
    } else if (kind == Beam::NO_RETURN) {
      rep.n_no_return++;
    } else {
      rep.n_invalid++;
    }
  }
  return rep;
}

struct Command { double v; double omega; std::string reason; };

// The state of the avoider and its rule. step() is called once per scan.
class Avoider
{
public:
  enum class State { FORWARD, TURN };
  State state = State::FORWARD;
  double turn_dir = 1.0;   // +1 left, -1 right; fixed for one turn

  Command step(const SectorReport & front, const SectorReport & left, const SectorReport & right)
  {
    if (front.status(STOP_DIST) == Status::UNKNOWN) {
      return {0.0, 0.0, "UNKNOWN: front " + front.describe() + " -> stop"};
    }
    if (state == State::FORWARD && front.nearest < STOP_DIST) {
      state = State::TURN;
      turn_dir = side_score(left) >= side_score(right) ? 1.0 : -1.0;  // chosen once
    } else if (state == State::TURN && front.nearest > CLEAR_DIST) {
      state = State::FORWARD;
    }
    char buf[64];
    if (state == State::TURN) {
      std::snprintf(buf, sizeof(buf), "TURN: front %.2f m, turning %s",
        front.nearest, turn_dir > 0 ? "left" : "right");
      return {0.0, turn_dir * TURN_SPEED, buf};
    }
    std::snprintf(buf, sizeof(buf), "FORWARD: front %.2f m", front.nearest);
    return {FORWARD_SPEED, 0.0, buf};
  }

private:
  static double side_score(const SectorReport & r)
  {
    return r.known() ? r.nearest : -1.0;   // how open a side is; -1 when unknown
  }
};

}  // namespace reactive_nav_cpp

#endif  // REACTIVE_NAV_CPP__AVOID_LOGIC_HPP_
