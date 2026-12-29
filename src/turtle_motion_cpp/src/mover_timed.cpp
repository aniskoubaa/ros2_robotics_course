// ros2_robotics_course — turtle_motion_cpp/src/mover_timed.cpp
// Lesson "Turtlesim Motion in C++":
// Move turtlesim forward and stop after a distance, measured with std::chrono.
// Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
//
//   ros2 run turtlesim turtlesim_node
//   ros2 run turtle_motion_cpp mover_timed
//   ros2 run turtle_motion_cpp mover_timed --ros-args -p distance:=2.0
//
// Corrected against the slide: the time is a double (the slide counted whole
// seconds), the node name is turtlesim_mover, and a zero Twist stops the turtle.
#include <chrono>
#include <memory>

#include "rclcpp/rclcpp.hpp"
#include "geometry_msgs/msg/twist.hpp"

using namespace std::chrono_literals;

class TurtlesimMover : public rclcpp::Node
{
public:
  TurtlesimMover()
  : Node("turtlesim_mover")
  {
    linear_speed_ = this->declare_parameter("speed", 0.3);
    max_distance_ = this->declare_parameter("distance", 3.0);
    publisher_ = this->create_publisher<geometry_msgs::msg::Twist>("/turtle1/cmd_vel", 10);
    timer_ = this->create_wall_timer(
      500ms, std::bind(&TurtlesimMover::timer_callback, this));
    t0_ = std::chrono::steady_clock::now();
  }

private:
  void timer_callback()
  {
    auto message = geometry_msgs::msg::Twist();
    message.linear.x = linear_speed_;

    auto t1 = std::chrono::steady_clock::now();
    double time_spent = std::chrono::duration<double>(t1 - t0_).count();
    double distance_moved = message.linear.x * time_spent;
    RCLCPP_INFO(
      this->get_logger(), "time spent = %.1f s   distance moved = %.2f m",
      time_spent, distance_moved);

    if (distance_moved >= max_distance_) {
      publisher_->publish(geometry_msgs::msg::Twist());   // zero velocity: stop
      RCLCPP_INFO(this->get_logger(), "The robot has stopped");
      rclcpp::shutdown();
      return;
    }
    publisher_->publish(message);
  }

  double linear_speed_;
  double max_distance_;
  std::chrono::steady_clock::time_point t0_;
  rclcpp::Publisher<geometry_msgs::msg::Twist>::SharedPtr publisher_;
  rclcpp::TimerBase::SharedPtr timer_;
};

int main(int argc, char * argv[])
{
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<TurtlesimMover>());
  rclcpp::shutdown();
  return 0;
}
