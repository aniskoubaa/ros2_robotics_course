# ros2_robotics_course — course_labs/c1_lab1_monitor.py
# Course 1 lab: measures a live run of the sensor and the statistics node.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 launch labs/launch/c1_lab1.launch.py          # terminal 1
#   ros2 run course_labs c1_lab1_monitor                # terminal 2 (or ./course monitor c1_lab1)
# Listens for 15 s, then asks /lab/stats and reads the parameter 'limit' of
# /lab_stats. Prints one PASS/FAIL line per check and writes the same lines to
#   $COURSE_LAB_DIR/submission/c1_lab1/monitor.txt
# (COURSE_LAB_DIR defaults to ~/ros2_ws/src/ros2_robotics_course/labs).
import os
import time

from course_interfaces.msg import IoTSensor
from course_interfaces.srv import SensorStats
import rclpy
from rclpy.node import Node
from rclpy.parameter_client import AsyncParameterClient

LISTEN_SECONDS = 15.0
EXPECTED_LIMIT = 25.0


class LabMonitor(Node):

    def __init__(self):
        super().__init__('lab_monitor')
        self.times = []
        self.temperatures = []
        self.bad_fields = 0
        self.create_subscription(IoTSensor, '/lab/readings', self.on_reading, 10)
        self.stats_client = self.create_client(SensorStats, '/lab/stats')
        self.params = AsyncParameterClient(self, 'lab_stats')

    def on_reading(self, msg):
        self.times.append(time.monotonic())
        self.temperatures.append(msg.temperature)
        if msg.id != 7 or msg.name != 'LAB01' or abs(msg.position.x - 24.658985) > 1e-4:
            self.bad_fields += 1

    def wait(self, future, timeout=5.0):
        rclpy.spin_until_future_complete(self, future, timeout_sec=timeout)
        return future.result() if future.done() else None


def lab_dir():
    default = os.path.expanduser('~/ros2_ws/src/ros2_robotics_course/labs')
    return os.environ.get('COURSE_LAB_DIR', default)


def main(args=None):
    rclpy.init(args=args)
    node = LabMonitor()
    lines = []

    def check(ok, text):
        line = ('PASS  ' if ok else 'FAIL  ') + text
        lines.append(line)
        print(line, flush=True)

    print('Listening to /lab/readings for %.0f s ...' % LISTEN_SECONDS, flush=True)
    end = time.monotonic() + LISTEN_SECONDS
    while time.monotonic() < end:
        rclpy.spin_once(node, timeout_sec=0.1)

    n = len(node.times)
    rate = (n - 1) / (node.times[-1] - node.times[0]) if n > 1 else 0.0
    check(n > 0, 'readings received: %d' % n)
    check(1.6 <= rate <= 2.4, 'publish rate: %.2f Hz (expected 2 Hz)' % rate)
    check(n > 0 and node.bad_fields == 0,
          'message fields (id, name, position): %d bad' % node.bad_fields)
    in_range = n > 0 and all(15.9 <= t <= 28.1 for t in node.temperatures)
    check(in_range, 'temperatures between 16 and 28 C')

    stats = None
    if node.stats_client.wait_for_service(timeout_sec=5.0):
        stats = node.wait(node.stats_client.call_async(SensorStats.Request()))
    check(stats is not None, 'service /lab/stats answers')
    if stats is not None:
        check(stats.count >= n, 'stats count %d >= readings seen %d' % (stats.count, n))
        seen_max = max(node.temperatures) if n else 0.0
        check(stats.max_temperature >= seen_max - 0.01,
              'stats max %.2f >= max seen %.2f' % (stats.max_temperature, seen_max))
        check(16.0 <= stats.mean_temperature <= 28.0,
              'stats mean %.2f C is a temperature' % stats.mean_temperature)

    limit = None
    if node.params.wait_for_services(timeout_sec=5.0):
        result = node.wait(node.params.get_parameters(['limit']))
        if result is not None and result.values:
            limit = result.values[0].double_value
    check(limit == EXPECTED_LIMIT,
          'launch file sets limit = %s (expected %.1f)' % (limit, EXPECTED_LIMIT))
    if stats is not None and limit is not None:
        check(stats.alarms > 0, 'alarms raised above %.1f C: %d' % (limit, stats.alarms))

    failed = sum(1 for line in lines if line.startswith('FAIL'))
    summary = 'RESULT: %d checks, %d failed' % (len(lines), failed)
    print(summary, flush=True)
    out = os.path.join(lab_dir(), 'submission', 'c1_lab1')
    try:
        os.makedirs(out, exist_ok=True)
        with open(os.path.join(out, 'monitor.txt'), 'w') as f:
            f.write('\n'.join(lines + [summary]) + '\n')
        print('Written to %s/monitor.txt' % out, flush=True)
    except OSError as e:
        print('Could not write the result file: %s' % e, flush=True)
    node.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()
