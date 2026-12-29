// ros2_robotics_course — turtle_motion_cpp/src/go_to_goal.cpp
// Lesson "Turtlesim Motion in C++":
// Go to a goal in C++. A subscriber gives the pose, a timer runs the P controller.
// Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
//
//   ros2 run turtlesim turtlesim_node
//   ros2 run turtle_motion_cpp go_to_goal --ros-args -p x:=2.0 -p y:=8.0
#include <chrono>
#include <cmath>
#include <memory>

#include "rclcpp/rclcpp.hpp"
#include "geometry_msgs/msg/twist.hpp"
#include "turtlesim/msg/pose.hpp"
#include "turtle_motion_cpp/go_to_goal_math.hpp"

using namespace std::chrono_literals;
using std::placeholders::_1;

class GoToGoal : public rclcpp::Node
{
public:
  GoToGoal()
  : Node("go_to_goal")
  {
    goal_x_ = this->declare_parameter("x", 2.0);
    goal_y_ = this->declare_parameter("y", 8.0);
    k_linear_ = this->declare_parameter("k_linear", 1.0);
    k_angular_ = this->declare_parameter("k_angular", 4.0);
    tolerance_ = this->declare_parameter("tolerance", 0.1);

    publisher_ = this->create_publisher<geometry_msgs::msg::Twist>("/turtle1/cmd_vel", 10);
    subscriber_ = this->create_subscription<turtlesim::msg::Pose>(
      "/turtle1/pose", 10, std::bind(&GoToGoal::pose_callback, this, _1));
    timer_ = this->create_wall_timer(50ms, std::bind(&GoToGoal::control_loop, this));
    RCLCPP_INFO(this->get_logger(), "Going to the goal (%.1f, %.1f)", goal_x_, goal_y_);
  }

private:
  void pose_callback(const turtlesim::msg::Pose & msg)
  {
    pose_ = msg;
    have_pose_ = true;
  }

  void control_loop()
  {
    if (!have_pose_) {
      return;    // no pose yet: do not move blind
    }
    auto c = turtle_motion_cpp::go_to_goal_command(
      pose_.x, pose_.y, pose_.theta, goal_x_, goal_y_, k_linear_, k_angular_);

    geometry_msgs::msg::Twist cmd;
    if (c.distance < tolerance_) {
      publisher_->publish(cmd);   // zero velocity
      RCLCPP_INFO(
        this->get_logger(), "Goal reached: x=%.2f y=%.2f (distance error %.2f m)",
        pose_.x, pose_.y, c.distance);
      rclcpp::shutdown();
      return;
    }
    cmd.linear.x = c.linear;
    cmd.angular.z = c.angular;
    publisher_->publish(cmd);
    RCLCPP_INFO_THROTTLE(
      this->get_logger(), *this->get_clock(), 500, "distance error = %.2f m", c.distance);
  }

  double goal_x_, goal_y_, k_linear_, k_angular_, tolerance_;
  bool have_pose_ = false;
  turtlesim::msg::Pose pose_;
  rclcpp::Publisher<geometry_msgs::msg::Twist>::SharedPtr publisher_;
  rclcpp::Subscription<turtlesim::msg::Pose>::SharedPtr subscriber_;
  rclcpp::TimerBase::SharedPtr timer_;
};

int main(int argc, char * argv[])
{
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<GoToGoal>());
  rclcpp::shutdown();
  return 0;
}
