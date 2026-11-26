# ros2_robotics_course — labs/tests/test_c1_lab1.py
# Checks of the course 1 lab that run WITHOUT a robot or other nodes:
#   ./course check c1_lab1
#   (or: python3 -m pytest labs/tests/test_c1_lab1.py -v)
# COURSE_LAB_SOLUTIONS=1 runs the same checks against the reference solution.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
import importlib
import importlib.util
import math
import os

from course_interfaces.msg import IoTSensor
from course_interfaces.srv import SensorStats
import pytest

SOLUTIONS = os.environ.get('COURSE_LAB_SOLUTIONS') == '1'
PKG = 'course_labs.solutions' if SOLUTIONS else 'course_labs'
sensor = importlib.import_module(PKG + '.c1_lab1_sensor')
stats_mod = importlib.import_module(PKG + '.c1_lab1_stats')

HERE = os.path.dirname(os.path.abspath(__file__))
if SOLUTIONS:
    LAUNCH = os.path.join(os.path.dirname(sensor.__file__), 'c1_lab1_launch.py')
else:
    LAUNCH = os.path.join(HERE, '..', 'launch', 'c1_lab1.launch.py')


# ---- TODO 1: make_reading ------------------------------------------------
def test_todo1_reading_is_an_iot_sensor_message():
    msg = sensor.make_reading(0.0)
    assert isinstance(msg, IoTSensor), 'make_reading must return an IoTSensor'


def test_todo1_fixed_fields():
    msg = sensor.make_reading(3.0)
    assert msg.id == 7
    assert msg.name == 'LAB01'
    assert msg.humidity == pytest.approx(40.0)
    assert msg.position.x == pytest.approx(24.658985)
    assert msg.position.y == pytest.approx(46.27845)
    assert msg.position.z == 0.0


def test_todo1_temperature_follows_the_room():
    for t in (0.0, 5.0, 10.0, 15.0, 7.3):
        expected = 22.0 + 6.0 * math.sin(2.0 * math.pi * t / 20.0)
        assert sensor.make_reading(t).temperature == pytest.approx(expected, abs=1e-4)


# ---- TODO 2: update_stats ------------------------------------------------
def test_todo2_first_reading():
    s = stats_mod.update_stats(stats_mod.new_stats(), 21.5, 25.0)
    assert s['count'] == 1
    assert s['total'] == pytest.approx(21.5)
    assert s['max'] == pytest.approx(21.5)
    assert s['alarms'] == 0


def test_todo2_max_and_alarms():
    s = stats_mod.new_stats()
    for t in (20.0, 26.0, 24.0, 25.0, 27.5):
        s = stats_mod.update_stats(s, t, 25.0)
    assert s['count'] == 5
    assert s['total'] == pytest.approx(122.5)
    assert s['max'] == pytest.approx(27.5)
    assert s['alarms'] == 2, 'only 26.0 and 27.5 are strictly above 25.0'


def test_todo2_negative_temperatures():
    s = stats_mod.new_stats()
    for t in (-5.0, -2.0):
        s = stats_mod.update_stats(s, t, 25.0)
    assert s['max'] == pytest.approx(-2.0), 'max must work below zero too'


# ---- TODO 3: fill_response -----------------------------------------------
def test_todo3_mean_and_max():
    s = stats_mod.new_stats()
    for t in (20.0, 22.0, 27.0):
        s = stats_mod.update_stats(s, t, 25.0)
    r = stats_mod.fill_response(s, SensorStats.Response())
    assert r.count == 3
    assert r.mean_temperature == pytest.approx(23.0, abs=1e-4)
    assert r.max_temperature == pytest.approx(27.0)
    assert r.alarms == 1


def test_todo3_no_reading_yet():
    r = stats_mod.fill_response(stats_mod.new_stats(), SensorStats.Response())
    assert r.count == 0
    assert r.mean_temperature == 0.0
    assert r.max_temperature == 0.0


# ---- TODO 4: the launch file ---------------------------------------------
def load_launch():
    spec = importlib.util.spec_from_file_location('c1_lab1_launch', LAUNCH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.generate_launch_description()


def key_text(key):
    # launch_ros stores a parameter name as a tuple of substitutions.
    if isinstance(key, tuple):
        return ''.join(getattr(part, 'text', str(part)) for part in key)
    return key


def test_todo4_launch_starts_both_nodes():
    from launch_ros.actions import Node
    nodes = [e for e in load_launch().entities if isinstance(e, Node)]
    executables = sorted(n.node_executable for n in nodes)
    assert executables == ['c1_lab1_sensor', 'c1_lab1_stats']
    assert all(n.node_package == 'course_labs' for n in nodes)


def test_todo4_launch_sets_the_limit():
    from launch_ros.actions import Node
    for n in load_launch().entities:
        if isinstance(n, Node) and n.node_executable == 'c1_lab1_stats':
            params = n._Node__parameters or []
            values = {key_text(k): v for p in params if isinstance(p, dict)
                      for k, v in p.items()}
            assert values.get('limit') == 25.0, 'set the parameter limit to 25.0'
            return
    pytest.fail('no c1_lab1_stats node in the launch file')
