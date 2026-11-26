// ros2_robotics_course — ros2_basics_cpp/src/talker.cpp
// The C++ talker (lesson 7d): publishes "Hello, world! <n>" on the topic
// "topic" every 500 ms. Same topic and type as the Python talker.
// Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#include <chrono>
#include <functional>
#include <memory>
#include <string>

#include "rclcpp/rclcpp.hpp"
#include "std_msgs/msg/string.hpp"

using namespace std::chrono_literals;

class MinimalPublisher : public rclcpp::Node
{
public:
  MinimalPublisher()
  : Node("minimal_publisher"), count_(0)
  {
    // A publisher: message type, topic name, queue size.
    publisher_ = this->create_publisher<std_msgs::msg::String>("topic", 10);
    // A timer calls timer_callback() every 500 ms.
    timer_ = this->create_wall_timer(
      500ms, std::bind(&MinimalPublisher::timer_callback, this));
  }

private:
  void timer_callback()
  {
    auto message = std_msgs::msg::String();
    message.data = "Hello, world! " + std::to_string(count_++);
    RCLCPP_INFO(this->get_logger(), "Publishing: '%s'", message.data.c_str());
    publisher_->publish(message);
  }

  rclcpp::TimerBase::SharedPtr timer_;
  rclcpp::Publisher<std_msgs::msg::String>::SharedPtr publisher_;
  size_t count_;
};

int main(int argc, char * argv[])
{
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<MinimalPublisher>());
  rclcpp::shutdown();
  return 0;
}
