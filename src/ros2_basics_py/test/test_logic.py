# ros2_robotics_course — ros2_basics_py/test/test_logic.py
# Unit tests of the course-1 Python nodes. They create real rclpy nodes
# (no other process is needed) and call the callbacks directly.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
import random

from course_interfaces.msg import IoTSensor
from course_interfaces.srv import AddTwoInts, RectangleArea
import pytest
import rclpy
from rclpy.parameter import Parameter
from ros2_basics_py import iot_publisher, rectangle_area
from ros2_basics_py.add_two_ints_server import MinimalService
from ros2_basics_py.listener import MinimalSubscriber
from ros2_basics_py.param_talker import ParamTalker
from ros2_basics_py.rectangle_server import RectangleAreaServer
from ros2_basics_py.talker import MinimalPublisher
from std_msgs.msg import String


@pytest.fixture(scope='module', autouse=True)
def ros():
    rclpy.init()
    yield
    rclpy.shutdown()


def test_talker_counts_and_formats():
    node = MinimalPublisher()
    assert node.get_name() == 'minimal_publisher'
    node.timer_callback()
    node.timer_callback()
    assert node.i == 2
    assert node.publisher_.topic_name == '/topic'
    assert node.timer.timer_period_ns == 500_000_000
    node.destroy_node()


def test_listener_subscribes_to_topic():
    node = MinimalSubscriber()
    assert node.subscription.topic_name == '/topic'
    assert node.subscription.msg_type is String
    node.listener_callback(String(data='Hello World: 0'))  # must not raise
    node.destroy_node()


def test_param_talker_defaults_and_live_greeting():
    node = ParamTalker()
    assert node.get_parameter('greeting').value == 'Hello World'
    assert node.get_parameter('period').value == 0.5
    assert node.timer.timer_period_ns == 500_000_000
    node.set_parameters([Parameter('greeting', Parameter.Type.STRING, 'Salam')])
    node.timer_callback()
    assert node.i == 1
    # period is read-only: setting it must fail.
    result = node.set_parameters([Parameter('period', Parameter.Type.DOUBLE, 2.0)])
    assert not result[0].successful
    node.destroy_node()


def test_iot_message_fields_and_position_fix():
    node = iot_publisher.MinimalPublisher()
    random.seed(1)
    for _ in range(50):
        msg = node.make_message()
        assert isinstance(msg, IoTSensor)
        assert msg.id == 1 and msg.name == 'HUMTEMP01'
        assert msg.temperature in {10.0, 11.0, 12.0, 13.0, 14.0}
        assert 20.0 <= msg.humidity <= 49.0 and msg.humidity.is_integer()
    # The slide's MISTAKE set x twice; the corrected node keeps x and sets z.
    assert msg.position.x == pytest.approx(24.658985)
    assert msg.position.y == pytest.approx(46.27845)
    assert msg.position.z == 0.0
    node.destroy_node()


def test_float_randrange_fails_on_this_python():
    # Why the slide code was changed: Python 3.12 refuses float arguments.
    with pytest.raises(TypeError):
        random.randrange(10.0, 15.0, 1.0)


def test_add_two_ints_callback():
    node = MinimalService()
    response = node.add_two_ints_callback(
        AddTwoInts.Request(a=3, b=6), AddTwoInts.Response())
    assert response.sum == 9
    response = node.add_two_ints_callback(
        AddTwoInts.Request(a=-5, b=2), AddTwoInts.Response())
    assert response.sum == -3
    node.destroy_node()


def test_rectangle_area_logic():
    assert rectangle_area.rectangle_area(3.0, 4.0) == 12.0
    assert rectangle_area.rectangle_area(0.0, 4.0) == 0.0
    with pytest.raises(ValueError):
        rectangle_area.rectangle_area(-1.0, 4.0)


def test_rectangle_server_callback():
    node = RectangleAreaServer()
    ok = node.area_callback(
        RectangleArea.Request(width=3.0, length=4.0), RectangleArea.Response())
    assert ok.area == 12.0
    bad = node.area_callback(
        RectangleArea.Request(width=-3.0, length=4.0), RectangleArea.Response())
    assert bad.area == -1.0
    node.destroy_node()
