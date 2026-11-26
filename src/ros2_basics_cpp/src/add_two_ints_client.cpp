// ros2_robotics_course — ros2_basics_cpp/src/add_two_ints_client.cpp
// The C++ AddTwoInts client (lesson 9g):
//   ros2 run ros2_basics_cpp add_two_ints_client 3 6
// Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#include <chrono>
#include <cstdlib>
#include <memory>

#include "course_interfaces/srv/add_two_ints.hpp"
#include "rclcpp/rclcpp.hpp"

using namespace std::chrono_literals;
using AddTwoInts = course_interfaces::srv::AddTwoInts;

int main(int argc, char ** argv)
{
  rclcpp::init(argc, argv);
  if (argc != 3) {
    RCLCPP_INFO(rclcpp::get_logger("add_two_ints_client"), "usage: add_two_ints_client X Y");
    rclcpp::shutdown();
    return 1;
  }

  auto node = rclcpp::Node::make_shared("add_two_ints_client");
  auto client = node->create_client<AddTwoInts>("add_two_ints");

  auto request = std::make_shared<AddTwoInts::Request>();
  request->a = atoll(argv[1]);
  request->b = atoll(argv[2]);

  // Wait until a server offers the service.
  while (!client->wait_for_service(1s)) {
    if (!rclcpp::ok()) {
      RCLCPP_ERROR(node->get_logger(), "Interrupted while waiting for the service. Exiting.");
      return 0;
    }
    RCLCPP_INFO(node->get_logger(), "service not available, waiting again...");
  }

  // Send the request, then spin until the response is in the future.
  auto result = client->async_send_request(request);
  if (rclcpp::spin_until_future_complete(node, result) ==
    rclcpp::FutureReturnCode::SUCCESS)
  {
    RCLCPP_INFO(
      node->get_logger(), "Result of add_two_ints: %ld + %ld = %ld",
      static_cast<long>(request->a), static_cast<long>(request->b),
      static_cast<long>(result.get()->sum));
  } else {
    RCLCPP_ERROR(node->get_logger(), "Failed to call service add_two_ints");
  }

  rclcpp::shutdown();
  return 0;
}
