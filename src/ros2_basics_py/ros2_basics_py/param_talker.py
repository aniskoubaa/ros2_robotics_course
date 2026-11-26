# ros2_robotics_course — ros2_basics_py/param_talker.py
# A talker whose message and rate are parameters (lesson 7e, in code).
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 run ros2_basics_py param_talker
#   ros2 param set /param_talker greeting "Salam"        # changes the next message
#   ros2 run ros2_basics_py param_talker --ros-args -p period:=2.0
#   ros2 launch ros2_basics_py param_talker.launch.py    # reads config/param_talker.yaml
from rcl_interfaces.msg import FloatingPointRange, ParameterDescriptor
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from std_msgs.msg import String


class ParamTalker(Node):

    def __init__(self):
        super().__init__('param_talker')
        # 1. Declare every parameter with a default value. The descriptor
        #    is what `ros2 param describe` prints.
        self.declare_parameter(
            'greeting', 'Hello World',
            ParameterDescriptor(description='Text at the start of each message'))
        self.declare_parameter(
            'period', 0.5,
            ParameterDescriptor(
                description='Seconds between two messages (read at start only)',
                read_only=True,
                floating_point_range=[FloatingPointRange(
                    from_value=0.1, to_value=5.0, step=0.0)]))

        # 2. Read the period once: the timer is created with it.
        period = self.get_parameter('period').value
        self.publisher_ = self.create_publisher(String, 'topic', 10)
        self.timer = self.create_timer(period, self.timer_callback)
        self.i = 0
        self.get_logger().info('Publishing every %.1f s' % period)

    def timer_callback(self):
        # 3. Read the greeting at every tick, so `ros2 param set` changes
        #    the very next message without restarting the node.
        greeting = self.get_parameter('greeting').value
        msg = String()
        msg.data = '%s: %d' % (greeting, self.i)
        self.publisher_.publish(msg)
        self.get_logger().info('Publishing: "%s"' % msg.data)
        self.i += 1


def main(args=None):
    rclpy.init(args=args)
    node = ParamTalker()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass  # Ctrl+C: stop without a traceback
    node.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()
