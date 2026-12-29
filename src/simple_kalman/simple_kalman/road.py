"""
A small road simulator with a window, like turtlesim.

The car drives 60 steps of 0.5 m. It publishes the move of the wheels and the GPS, and it
draws the estimate of the filter. The drive starts when a node subscribes to /wheels, and
it goes back to the start when this node ends.

Parameters: tunnel (default true), no GPS from step 20 to 30; ice (default false), the wheels
slip 2 m at step 40; seed (default 5), the random numbers of the GPS;
dpi (default 100), larger text on a large screen.
"""
import random

from geometry_msgs.msg import PoseWithCovarianceStamped
import matplotlib
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64

STEPS, MOVE, WHEELS = 60, 0.5, 1.03      # the wheels measure 3 % too much
TUNNEL, ICE = range(20, 30), range(40, 44)
GPS_ERROR = 0.3 ** 0.5
ORANGE, BLUE, GREEN, INK = '#d97706', '#2563eb', '#059669', '#0f172a'


class Road(Node):

    def __init__(self):
        super().__init__('road')
        self.declare_parameter('tunnel', True)
        self.declare_parameter('ice', False)
        self.declare_parameter('seed', 5)
        self.declare_parameter('dpi', 100)
        self.wheels_publisher = self.create_publisher(Float64, 'wheels', 10)
        self.gps_publisher = self.create_publisher(Float64, 'gps', 10)
        self.create_subscription(PoseWithCovarianceStamped, 'estimate', self.on_estimate, 10)
        self.reset()
        self.create_timer(0.5, self.step)

    def reset(self):
        self.count = 0
        self.true = self.wheels = 0.0
        self.gps = self.estimate = None
        self.rows = []
        self.result = ''
        self.random = random.Random(self.get_parameter('seed').value)

    def on_estimate(self, msg):
        self.estimate = (msg.pose.pose.position.x, msg.pose.covariance[0])

    def step(self):
        """Drive one step, and publish the two sensors."""
        if self.wheels_publisher.get_subscription_count() == 0:
            if self.count:
                self.reset()
            return
        if self.count:                       # the answer of the filter to the last step
            self.rows.append((self.count, self.true, self.wheels, self.gps, self.estimate))
        if self.count == STEPS:
            self.count += 1
            self.summary()
        if self.count >= STEPS:
            return
        slips = self.get_parameter('ice').value and self.count in ICE
        self.true += 0.0 if slips else MOVE
        self.wheels += MOVE * WHEELS
        noise = self.random.gauss(0.0, GPS_ERROR)
        dark = self.get_parameter('tunnel').value and self.count in TUNNEL
        self.gps = None if dark else self.true + noise
        self.wheels_publisher.publish(Float64(data=MOVE * WHEELS))
        if self.gps is not None:
            self.gps_publisher.publish(Float64(data=self.gps))
        self.count += 1

    def summary(self):
        def rms(errors):
            return (sum(e * e for e in errors) / max(1, len(errors))) ** 0.5
        wheels = rms([w - t for _, t, w, _, _ in self.rows])
        gps = rms([g - t for _, t, _, g, _ in self.rows if g is not None])
        kalman = rms([e[0] - t for _, t, _, _, e in self.rows if e])
        self.result = (f'typical error:  wheels {wheels:.2f}   GPS {gps:.2f}   '
                       f'filter {kalman:.2f} m')
        self.get_logger().info(self.result)


class Window:

    def __init__(self, road):
        import matplotlib.pyplot as plt
        self.plt, self.road = plt, road
        plt.rcParams.update({'toolbar': 'None', 'font.size': 11,
                             'figure.dpi': road.get_parameter('dpi').value})
        self.figure, (self.top, self.low) = plt.subplots(
            2, 1, num='Road', figsize=(8.6, 6.4), gridspec_kw={'height_ratios': [1, 1.7]})
        self.figure.subplots_adjust(left=0.09, right=0.97, top=0.93, bottom=0.10, hspace=0.32)
        self.drawn = None

    def draw(self):
        road = self.road
        ice, tunnel = (road.get_parameter(name).value for name in ('ice', 'tunnel'))
        state = (len(road.rows), ice, tunnel, road.result)
        if state != self.drawn:
            self.drawn = state
            self.draw_road(self.top, ice, tunnel)
            self.draw_errors(self.low, ice, tunnel)
            self.figure.canvas.draw_idle()
        self.plt.pause(0.02)

    def draw_road(self, ax, ice, tunnel):
        rows = self.road.rows
        _, true, wheels, gps, estimate = rows[-1] if rows else (0, 0.0, 0.0, None, None)
        ax.clear()
        ax.set(xlim=(true - 4, true + 4), ylim=(-1.6, 1.6), yticks=[], xlabel='position (m)')
        ax.axhspan(-0.8, 0.8, color='#e2e8f0', zorder=0)
        if tunnel:
            ax.axvspan(TUNNEL[0] * MOVE, (TUNNEL[-1] + 1) * MOVE, color='#94a3b8', zorder=1)
        if ice:
            ax.axvspan(ICE[0] * MOVE - 0.4, ICE[0] * MOVE + 0.4, color='#7dd3fc', zorder=1)
        ax.add_patch(self.plt.Rectangle((true - 0.45, -0.35), 0.9, 0.7, color=INK, zorder=3))
        ax.plot([wheels], [-1.2], 's', color=ORANGE, ms=12)
        if gps is not None:
            ax.plot([gps], [1.2], 'o', color=BLUE, ms=12)
        if estimate:
            half = 2 * estimate[1] ** 0.5
            ax.plot([estimate[0] - half, estimate[0] + half], [0, 0],
                    color=GREEN, lw=7, alpha=0.6, zorder=4)
            ax.plot([estimate[0]], [0], 'D', color=GREEN, ms=11, zorder=5)
        ax.set_title('black: the car   green: the filter and its doubt', fontsize=11)

    def draw_errors(self, ax, ice, tunnel):
        rows = self.road.rows
        ax.clear()
        ax.set(xlim=(0, STEPS), ylim=(-2.0, 3.2), xlabel='step', ylabel='error (m)')
        ax.axhline(0, color=INK, lw=1)
        ax.set_title(self.road.result, fontsize=11, fontweight='bold')
        if tunnel:
            ax.axvspan(TUNNEL[0], TUNNEL[-1] + 1, color='#cbd5e1', zorder=0)
            ax.text(25, -1.8, 'tunnel', ha='center')
        if ice:
            ax.axvspan(ICE[0], ICE[-1] + 1, color='#bae6fd', zorder=0)
            ax.text(42, -1.8, 'ice', ha='center')
        fixes = [(n, g - t) for n, t, _, g, _ in rows if g is not None]
        ax.plot([n for n, *_ in rows], [w - t for _, t, w, _, _ in rows],
                color=ORANGE, lw=2.5, label='wheels')
        ax.plot([f[0] for f in fixes], [f[1] for f in fixes], 'o',
                color=BLUE, ms=5, alpha=0.7, label='GPS')
        good = [(n, e[0] - t, 2 * e[1] ** 0.5) for n, t, _, _, e in rows if e]
        steps = [g[0] for g in good]
        ax.fill_between(steps, [g[1] - g[2] for g in good], [g[1] + g[2] for g in good],
                        color=GREEN, alpha=0.25)
        ax.plot(steps, [g[1] for g in good], color=GREEN, lw=3, label='filter')
        ax.legend(loc='upper left', ncol=3, frameon=False)


def main():
    matplotlib.use('TkAgg')
    rclpy.init()
    road = Road()
    window = Window(road)
    try:
        while rclpy.ok() and window.plt.fignum_exists('Road'):
            for _ in range(5):
                rclpy.spin_once(road, timeout_sec=0.0)
            window.draw()
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    main()
