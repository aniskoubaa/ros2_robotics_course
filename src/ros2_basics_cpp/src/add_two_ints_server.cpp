// ros2_robotics_course — ros2_basics_cpp/src/add_two_ints_server.cpp
// The C++ AddTwoInts server on "add_two_ints" (lesson 8g).
// Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#include <memory>

#include "course_interfaces/srv/add_two_ints.hpp"
#include "rclcpp/rclcpp.hpp"

using AddTwoInts = course_interfaces::srv::AddTwoInts;

// The callback: read the request, fill the response.
void add(
  const std::shared_ptr<AddTwoInts::Request> request,
  std::shared_ptr<AddTwoInts::Response> response)
{
  response->sum = request->a + request->b;
  RCLCPP_INFO(
    rclcpp::get_logger("add_two_ints_server"),
    "Incoming request: a = %ld, b = %ld. Sending sum = %ld",
    static_cast<long>(request->a), static_cast<long>(request->b),
    static_cast<long>(response->sum));
}

int main(int argc, char ** argv)
{
  rclcpp::init(argc, argv);

  auto node = rclcpp::Node::make_shared("add_two_ints_server");
  auto service = node->create_service<AddTwoInts>("add_two_ints", &add);

  RCLCPP_INFO(node->get_logger(), "Ready to add two ints.");

  rclcpp::spin(node);
  rclcpp::shutdown();
  return 0;
}
