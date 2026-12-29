# ros2_robotics_course — reactive_nav_py/cmd_vel.py
# Publish the velocity type that /cmd_vel really carries.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.

"""
Publish the velocity type that /cmd_vel really carries.

Course 2, lesson "Obstacle Avoidance on TurtleBot3"
(pattern from EE 414 robot_io.py). bug_algorithms_py
imports it too.

On ROS 2 Jazzy the TurtleBot3 Gazebo bridge subscribes to /cmd_vel as
geometry_msgs/msg/TwistStamped; turtlesim uses geometry_msgs/msg/Twist.
A publisher of the other type matches no subscriber and prints NO error:
the robot does not move. Check with:  ros2 topic type /cmd_vel
"""

import time

from geometry_msgs.msg import Twist, TwistStamped

TYPES = {
    'geometry_msgs/msg/TwistStamped': TwistStamped,
    'geometry_msgs/msg/Twist': Twist,
}


def pick_type(type_names):
    """Return TwistStamped or Twist from the names the graph reports, else None."""
    for name in ('geometry_msgs/msg/TwistStamped', 'geometry_msgs/msg/Twist'):
        if name in (type_names or []):
            return TYPES[name]
    return None


def resolve_twist_type(node, topic='/cmd_vel', timeout=3.0, default=TwistStamped):
    """Ask the graph which type `topic` carries; `default` if nobody is there."""
    topic = topic if topic.startswith('/') else '/' + topic
    deadline = time.monotonic() + timeout
    while True:
        graph = node.get_topic_names_and_types()
        for name, types in graph:
            if name == topic and pick_type(types):
                return pick_type(types), True
        if time.monotonic() >= deadline:
            return default, False
        time.sleep(0.1)


def make_twist(msg_type, v, omega, stamp=None):
    """Build a Twist or a TwistStamped with forward speed v and turn rate omega."""
    if msg_type is TwistStamped:
        msg = TwistStamped()
        if stamp is not None:
            msg.header.stamp = stamp
        msg.header.frame_id = 'base_link'
        msg.twist.linear.x = float(v)
        msg.twist.angular.z = float(omega)
        return msg
    msg = Twist()
    msg.linear.x = float(v)
    msg.angular.z = float(omega)
    return msg


class CmdVel:
    """A /cmd_vel publisher of the right type, with a repeated stop()."""

    def __init__(self, node, topic='cmd_vel', type_name='auto', timeout=3.0):
        self.node = node
        if type_name in ('Twist', 'TwistStamped'):
            self.msg_type, how = TYPES['geometry_msgs/msg/' + type_name], 'parameter'
        else:
            self.msg_type, found = resolve_twist_type(node, topic, timeout)
            how = 'graph' if found else 'default: nobody on the topic yet'
        self.pub = node.create_publisher(self.msg_type, topic, 10)
        name = topic.lstrip('/')
        node.get_logger().info(
            f'/{name} type: geometry_msgs/msg/{self.msg_type.__name__} ({how})')

    def send(self, v, omega):
        stamp = self.node.get_clock().now().to_msg()
        self.pub.publish(make_twist(self.msg_type, v, omega, stamp))

    def stop(self, times=1):
        """Publish zero velocity `times` times (a topic does not retry)."""
        for i in range(times):
            self.send(0.0, 0.0)
            if i + 1 < times:
                time.sleep(0.02)
