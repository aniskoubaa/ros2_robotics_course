# ros2_robotics_course — diff_drive_driver_py/sim_board.py
# A simulated motor board on a virtual serial port: it reads the same lines as a real
# microcontroller, turns simulated motors, and answers with encoder ticks.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 run diff_drive_driver_py sim_board                    one motor, /tmp/motor_board
#   ros2 run diff_drive_driver_py sim_board --motors 2         a differential drive robot
#   ros2 run diff_drive_driver_py sim_board --battery 10       a weak battery
#   ros2 run diff_drive_driver_py sim_board --battery 10 --pid the board corrects the speed
#
# The motor model is simple: the wheel follows the average voltage with a delay of 0.15 s.
import argparse
import math
import os
import pty
import time
import tty

from diff_drive_driver_py.protocol import decode_speeds, encode_ticks

MAX_SPEED = 20.0         # rad/s of the wheel at 100 % duty cycle and 12 V
TICKS_PER_TURN = 1320    # 44 ticks per motor turn x gear ratio 30
TIME_LIMIT = 0.5         # s: the board also stops when no line arrives
DELAY = 0.15             # s: how slowly the wheel follows the voltage
DT = 0.02                # s between two corrections (--pid)
KP, KI = 0.05, 0.3       # the same gains as in motor_board_pid.ino


class Board:
    """The program of the microcontroller, and its motors. No serial port here."""

    def __init__(self, motors=1, battery=12.0, pid=False):
        self.battery = battery
        self.target = [0.0] * motors
        self.duty = [0.0] * motors
        self.speed = [0.0] * motors          # real wheel speed, rad/s
        self.angle = [0.0] * motors          # real wheel angle, rad
        self.age = 0.0
        self.buffer = b''
        self.pid = pid
        self.integral = [0.0] * motors
        self.last_ticks = [0] * motors
        self.wait = 0.0                      # s since the last correction

    def receive(self, data):
        """Add bytes from the serial port, and obey each complete line."""
        self.buffer += data
        *lines, self.buffer = self.buffer.split(b'\n')
        for line in lines:
            speeds = decode_speeds(line.decode(errors='ignore'))
            if speeds is not None and len(speeds) == len(self.target):
                self.target = speeds
                self.age = 0.0

    def step(self, dt):
        """Move the simulation by dt seconds."""
        self.age += dt
        if self.age > TIME_LIMIT:
            self.target = [0.0] * len(self.target)
        self.wait += dt
        if not self.pid:
            self.duty = [max(-1.0, min(1.0, t / MAX_SPEED)) for t in self.target]
        elif self.wait >= DT - 1e-9:
            self.control(self.wait)
            self.wait = 0.0
        for i in range(len(self.target)):
            final = self.duty[i] * MAX_SPEED * self.battery / 12.0
            self.speed[i] += (final - self.speed[i]) * min(1.0, dt / DELAY)
            self.angle[i] += self.speed[i] * dt

    def control(self, dt):
        """Compare the measured speed with the command, and correct the duty cycle."""
        ticks = self.ticks()
        for i, target in enumerate(self.target):
            speed = (ticks[i] - self.last_ticks[i]) * 2 * math.pi / TICKS_PER_TURN / dt
            error = target - speed
            duty = target / MAX_SPEED + KP * error + KI * self.integral[i]
            if abs(duty) < 1.0:              # at the limit, the sum must not grow
                self.integral[i] += error * dt
            if target == 0.0:                # stop: no power, and forget the past
                self.integral[i] = duty = 0.0
            self.duty[i] = max(-1.0, min(1.0, duty))
        self.last_ticks = ticks

    def ticks(self):
        return [math.floor(a / (2 * math.pi) * TICKS_PER_TURN) for a in self.angle]


def open_port(link):
    """Create a virtual serial port, and give it an easy name."""
    ours, theirs = pty.openpty()
    tty.setraw(theirs)
    os.set_blocking(ours, False)
    if os.path.islink(link):
        os.remove(link)
    os.symlink(os.ttyname(theirs), link)
    return ours


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--port', default='/tmp/motor_board')
    parser.add_argument('--motors', type=int, default=1)
    parser.add_argument('--battery', type=float, default=12.0)
    parser.add_argument('--pid', action='store_true', help='keep the wheel speed')
    args, _ = parser.parse_known_args()
    board = Board(args.motors, args.battery, args.pid)
    port = open_port(args.port)
    print(f'simulated board on {args.port}, battery {args.battery:g} V', flush=True)
    start = last = time.monotonic()
    next_answer = next_print = 0.0
    try:
        while True:
            time.sleep(0.005)
            now = time.monotonic()
            try:
                board.receive(os.read(port, 1024))
            except BlockingIOError:
                pass                         # nothing to read now
            board.step(now - last)
            last = now
            t = now - start
            if t >= next_answer:             # 20 answers per second
                next_answer = t + 0.05
                try:
                    os.write(port, encode_ticks(int(t * 1000), board.ticks()))
                except BlockingIOError:
                    pass                     # nobody reads the answers
            if t >= next_print:              # one status line per second
                next_print = t + 1.0
                print('  '.join(f'duty {100 * d:4.0f} %  wheel {s:5.1f} rad/s'
                                for d, s in zip(board.duty, board.speed)), flush=True)
    except KeyboardInterrupt:
        pass
    os.remove(args.port)


if __name__ == '__main__':
    main()
