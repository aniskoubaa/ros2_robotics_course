"""
A drone in a window, like turtlesim. It moves only up and down.

mass * acceleration = thrust - weight - drag, with 1 kg and a drag of 1 N for each m/s.
It publishes /altitude and listens to /thrust. The flight starts with the first thrust, and
the drone is back on the ground when the controller ends. The last flight stays as a grey line.

Parameter: dpi (default 100), larger text on a large screen.
"""
import threading
import time

import matplotlib
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from std_msgs.msg import Float64

G, MASS, DRAG, MAX_THRUST = 9.81, 1.0, 1.0, 30.0
STEP, SECONDS, GOAL = 0.01, 30.0, 10.0
BLUE, GREEN, INK, GREY = '#2563eb', '#059669', '#0f172a', '#94a3b8'


def fly(z, speed, thrust):
    """Move the drone for 10 milliseconds."""
    thrust = max(0.0, min(MAX_THRUST, thrust))
    speed += (thrust - MASS * G - DRAG * speed) / MASS * STEP
    z += speed * STEP
    return (0.0, 0.0) if z < 0.0 else (z, speed)


class Drone(Node):

    def __init__(self):
        super().__init__('drone')
        self.declare_parameter('dpi', 100)
        self.publisher = self.create_publisher(Float64, 'altitude', 10)
        self.create_subscription(Float64, 'thrust', self.on_thrust, 10)
        self.curve, self.last = [], []
        self.reset()
        self.create_timer(STEP, self.step)

    def reset(self):
        if len(self.curve) > 200:                # longer than 2 seconds
            self.last = self.curve
        self.curve = []
        self.z = self.speed = 0.0
        self.thrust = self.clock = None

    def on_thrust(self, msg):
        self.thrust = msg.data

    def step(self):
        now = time.monotonic()
        if self.thrust is not None and self.count_publishers('thrust') == 0:
            self.reset()
        if self.thrust is not None:
            self.clock = self.clock or now
            while self.clock <= now:             # also right on a slow computer
                self.z, self.speed = fly(self.z, self.speed, self.thrust)
                self.curve.append(self.z)
                self.clock += STEP
        self.publisher.publish(Float64(data=self.z))


class Window:

    def __init__(self, drone):
        import matplotlib.pyplot as plt
        self.plt, self.drone = plt, drone
        plt.rcParams.update({'toolbar': 'None', 'font.size': 11,
                             'figure.dpi': drone.get_parameter('dpi').value})
        self.figure, (sky, plot) = plt.subplots(
            1, 2, num='Drone', figsize=(8.6, 6.4), gridspec_kw={'width_ratios': [1, 3.4]})
        self.figure.subplots_adjust(left=0.08, right=0.97, top=0.90, bottom=0.11, wspace=0.22)
        sky.set(xlim=(-1, 1), ylim=(-0.8, 16), xticks=[], ylabel='altitude (m)',
                facecolor='#e0f2fe')
        sky.axhspan(-0.8, -0.3, color='#a3a3a3')
        sky.axhline(GOAL, color=GREEN, ls='--', lw=2)
        self.body, = sky.plot([-0.55, 0.55], [0.0, 0.0], color=INK, lw=7)
        self.props, = sky.plot([-0.55, 0.55], [0.4, 0.4], '_', color=BLUE, ms=24, mew=5)
        plot.set(xlim=(0, SECONDS), ylim=(-0.8, 16), xlabel='time (s)')
        plot.axhline(GOAL, color=GREEN, ls='--', lw=2, label='goal')
        plot.grid(alpha=0.3)
        self.old, = plot.plot([], [], color=GREY, lw=2.5, label='last flight')
        self.line, = plot.plot([], [], color=BLUE, lw=3.5, label='altitude')
        plot.legend(loc='lower right', frameon=False)
        self.title = self.figure.suptitle('', fontsize=13, fontweight='bold')

    def draw(self):
        curve, last = list(self.drone.curve), self.drone.last
        z = curve[-1] if curve else 0.0
        self.body.set_ydata([z] * 2)
        self.props.set_ydata([z + 0.4] * 2)
        shown = curve[:int(SECONDS / STEP)]
        self.line.set_data([i * STEP for i in range(len(shown))], shown)
        self.old.set_data([i * STEP for i in range(len(last))], last)
        self.title.set_text(f'now {z:.2f} m     highest {max(curve, default=0.0):.2f} m')
        self.figure.canvas.draw_idle()
        self.plt.pause(0.04)


def spin(drone):
    try:
        rclpy.spin(drone)
    except ExternalShutdownException:
        pass


def main():
    matplotlib.use('TkAgg')
    rclpy.init()
    drone = Drone()
    window = Window(drone)
    threading.Thread(target=spin, args=(drone,), daemon=True).start()
    try:
        while rclpy.ok() and window.plt.fignum_exists('Drone'):
            window.draw()
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    main()
