// ros2_robotics_course — ros2_basics_cpp/src/iot_subscriber.cpp
// A C++ subscriber for the custom IoTSensor message (lesson 7g-7h):
// a C++ node reads what the Python iot_publisher sends.
// Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#include <functional>
#include <memory>

#include "course_interfaces/msg/io_t_sensor.hpp"
#include "rclcpp/rclcpp.hpp"

using std::placeholders::_1;
using IoTSensor = course_interfaces::msg::IoTSensor;

class IoTSubscriber : public rclcpp::Node
{
public:
  IoTSubscriber()
  : Node("iot_subscriber_cpp")
  {
    subscription_ = this->create_subscription<IoTSensor>(
      "iot_topic", 10, std::bind(&IoTSubscriber::callback, this, _1));
  }

private:
  void callback(const IoTSensor::SharedPtr msg) const
  {
    // The fields of a message are plain C++ members.
    RCLCPP_INFO(
      this->get_logger(), "id %d, %s: %.1f C, %.1f %%, at (%.6f, %.6f)",
      msg->id, msg->name.c_str(), msg->temperature, msg->humidity,
      msg->position.x, msg->position.y);
  }

  rclcpp::Subscription<IoTSensor>::SharedPtr subscription_;
};

int main(int argc, char * argv[])
{
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<IoTSubscriber>());
  rclcpp::shutdown();
  return 0;
}
