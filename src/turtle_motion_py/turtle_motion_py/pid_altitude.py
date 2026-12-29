# ros2_robotics_course — turtle_motion_py/pid_altitude.py
# Module "Feedback and PID Control":
# A PID controller node that holds the drone at a target altitude.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 run turtle_motion_py drone_altitude
#   ros2 run turtle_motion_py pid_altitude --ros-args -p kp:=4.0                    # P
#   ros2 run turtle_motion_py pid_altitude --ros-args -p kp:=4.0 -p ki:=1.0         # PI
#   ros2 run turtle_motion_py pid_altitude --ros-args -p kp:=4.0 -p ki:=1.0 -p kd:=3.0  # PID
#   ros2 run rqt_plot rqt_plot /drone/altitude/data /drone/setpoint/data
#
# The feedback loop:  measure altitude -> error -> PID -> thrust -> drone -> measure ...
import rclpy
from rclpy.node import Node
from rclpy.signals import SignalHandlerOptions
from std_msgs.msg import Float64

from turtle_motion_py.pid import PID


class PidAltitude(Node):

    DT = 0.02     # the controller runs 50 times per second

    def __init__(self):
        super().__init__('pid_altitude')
        kp = self.declare_parameter('kp', 4.0).value
        ki = self.declare_parameter('ki', 0.0).value
        kd = self.declare_parameter('kd', 0.0).value
        self.setpoint = self.declare_parameter('setpoint', 10.0).value
        self.pid = PID(kp, ki, kd, u_min=0.0, u_max=30.0)
        self.altitude = None
        self.time = 0.0
        self.altitude_subscriber = self.create_subscription(
            Float64, '/drone/altitude', self.altitude_callback, 10)
        self.thrust_publisher = self.create_publisher(Float64, '/drone/thrust', 10)
        self.setpoint_publisher = self.create_publisher(Float64, '/drone/setpoint', 10)
        self.timer = self.create_timer(self.DT, self.control_loop)
        self.get_logger().info(
            f'PID gains kp={kp} ki={ki} kd={kd}, target altitude {self.setpoint} m')

    def altitude_callback(self, msg):
        self.altitude = msg.data

    def control_loop(self):
        if self.altitude is None:        # no measurement yet: do nothing
            return
        thrust = Float64()
        thrust.data = self.pid.update(self.setpoint, self.altitude, self.DT)
        self.thrust_publisher.publish(thrust)
        target = Float64()
        target.data = self.setpoint
        self.setpoint_publisher.publish(target)

        self.time += self.DT
        error = self.setpoint - self.altitude
        self.get_logger().info(
            f't={self.time:5.1f} s   altitude={self.altitude:6.2f} m   '
            f'error={error:6.2f} m   thrust={thrust.data:5.1f} N',
            throttle_duration_sec=1.0)


def main(args=None):
    # We handle Ctrl-C ourselves (KeyboardInterrupt), so the node always ends cleanly.
    rclpy.init(args=args, signal_handler_options=SignalHandlerOptions.NO)
    node = PidAltitude()
    try:
        # spin in small steps, so Ctrl-C is seen even when no message arrives
        while rclpy.ok():
            rclpy.spin_once(node, timeout_sec=0.1)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()
