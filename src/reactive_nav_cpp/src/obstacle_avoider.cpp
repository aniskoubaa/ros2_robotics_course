// ros2_robotics_course — reactive_nav_cpp/obstacle_avoider.cpp
// Reactive obstacle avoidance for TurtleBot3 in C++: the thin ROS node.
// Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
//
// Course 2, lesson "Obstacle Avoidance on TurtleBot3"
// (C++ version of reactive_nav_py/obstacle_avoider.py).
//
//   ros2 launch course_worlds avoid_world.launch.py        # terminal 1
//   ros2 run reactive_nav_cpp obstacle_avoider              # terminal 2
//
// One scan in, one command out. No scan for 0.5 s: stop. Ctrl+C: zero
// velocity five times, then exit. /cmd_vel is TwistStamped (the Jazzy
// TurtleBot3); for turtlesim-style robots use -p cmd_vel_type:=Twist.

#include <atomic>
#include <chrono>
#include <csignal>
#include <memory>
#include <string>
#include <thread>

#include "geometry_msgs/msg/twist.hpp"
#include "geometry_msgs/msg/twist_stamped.hpp"
#include "rclcpp/rclcpp.hpp"
#include "reactive_nav_cpp/avoid_logic.hpp"
#include "sensor_msgs/msg/laser_scan.hpp"

using namespace std::chrono_literals;
using reactive_nav_cpp::Avoider;
using reactive_nav_cpp::sector_report;

constexpr double SCAN_TIMEOUT = 0.5;   // s: older than this, the robot is blind

std::atomic<bool> g_stop{false};       // set by Ctrl+C

class ObstacleAvoider : public rclcpp::Node
{
public:
  ObstacleAvoider()
  : Node("obstacle_avoider")
  {
    stamped_ = declare_parameter("cmd_vel_type", "TwistStamped") == "TwistStamped";
    if (stamped_) {
      pub_stamped_ = create_publisher<geometry_msgs::msg::TwistStamped>("cmd_vel", 10);
    } else {
      pub_twist_ = create_publisher<geometry_msgs::msg::Twist>("cmd_vel", 10);
    }
    RCLCPP_INFO(get_logger(), "/cmd_vel type: geometry_msgs/msg/%s",
      stamped_ ? "TwistStamped" : "Twist");
    scan_sub_ = create_subscription<sensor_msgs::msg::LaserScan>(
      "scan", rclcpp::SensorDataQoS(),
      std::bind(&ObstacleAvoider::on_scan, this, std::placeholders::_1));
    timer_ = create_wall_timer(100ms, std::bind(&ObstacleAvoider::check_scan, this));
  }

  void send(double v, double omega)
  {
    if (stamped_) {
      geometry_msgs::msg::TwistStamped msg;
      msg.header.stamp = now();
      msg.header.frame_id = "base_link";
      msg.twist.linear.x = v;
      msg.twist.angular.z = omega;
      pub_stamped_->publish(msg);
    } else {
      geometry_msgs::msg::Twist msg;
      msg.linear.x = v;
      msg.angular.z = omega;
      pub_twist_->publish(msg);
    }
  }

private:
  void on_scan(const sensor_msgs::msg::LaserScan & scan)    // one scan in ...
  {
    last_scan_ = std::chrono::steady_clock::now();
    have_scan_ = true;
    auto report = [&scan](reactive_nav_cpp::Sector s) {
        return sector_report(scan.ranges, scan.angle_min, scan.angle_increment,
                 scan.range_min, scan.range_max, s);
      };
    auto cmd = avoider_.step(
      report(reactive_nav_cpp::FRONT), report(reactive_nav_cpp::LEFT),
      report(reactive_nav_cpp::RIGHT));
    send(cmd.v, cmd.omega);                                   // ... one command out
    log(cmd.reason);
  }

  void check_scan()       // a timer calls it every 0.1 s
  {
    double age = std::chrono::duration<double>(
      std::chrono::steady_clock::now() - last_scan_).count();
    if (!have_scan_ || age > SCAN_TIMEOUT) {
      send(0.0, 0.0);
      char buf[64];
      std::snprintf(buf, sizeof(buf), "no /scan for %.1f s", age);
      log(std::string("STALE: ") + (have_scan_ ? buf : "no /scan yet") + " -> stop");
    }
  }

  void log(const std::string & reason)   // only when the kind of decision changes
  {
    std::string key = reason.substr(0, reason.find(':'));
    if (key == last_key_) {return;}
    last_key_ = key;
    if (key == "FORWARD" || key == "TURN") {
      RCLCPP_INFO(get_logger(), "%s", reason.c_str());
    } else {
      RCLCPP_WARN(get_logger(), "%s", reason.c_str());
    }
  }

  bool stamped_ = true;
  bool have_scan_ = false;
  std::chrono::steady_clock::time_point last_scan_;
  std::string last_key_;
  Avoider avoider_;
  rclcpp::Publisher<geometry_msgs::msg::TwistStamped>::SharedPtr pub_stamped_;
  rclcpp::Publisher<geometry_msgs::msg::Twist>::SharedPtr pub_twist_;
  rclcpp::Subscription<sensor_msgs::msg::LaserScan>::SharedPtr scan_sub_;
  rclcpp::TimerBase::SharedPtr timer_;
};

int main(int argc, char ** argv)
{
  // We handle Ctrl+C ourselves: the context must stay alive so the stop goes out.
  rclcpp::init(argc, argv, rclcpp::InitOptions(), rclcpp::SignalHandlerOptions::None);
  std::signal(SIGINT, [](int) {g_stop = true;});
  std::signal(SIGTERM, [](int) {g_stop = true;});
  auto node = std::make_shared<ObstacleAvoider>();
  rclcpp::executors::SingleThreadedExecutor executor;
  executor.add_node(node);
  while (rclcpp::ok() && !g_stop) {
    executor.spin_some(50ms);
    std::this_thread::sleep_for(5ms);
  }
  for (int i = 0; i < 5; ++i) {      // a topic does not retry
    node->send(0.0, 0.0);
    std::this_thread::sleep_for(20ms);
  }
  RCLCPP_INFO(node->get_logger(), "shutdown: zero velocity sent 5 times");
  rclcpp::shutdown();
  return 0;
}
