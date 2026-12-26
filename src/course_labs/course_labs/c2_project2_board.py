# ros2_robotics_course — course_labs/c2_project2_board.py
# Course 2, Project 2: the simulated motor board of the robot (given, do not change).
# It behaves like its data sheet, labs/c2_project2_robot_driver.md. A real robot has no such file:
# write your driver from the data sheet, not from this program.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   ros2 run course_labs c2_project2_board       the board alone, on /tmp/robot_board
import math
import os
import pty
import threading
import time
import tty

PORT = '/tmp/robot_board'
RADIUS, DISTANCE = 0.04, 0.24           # m
TICKS_PER_TURN = 1400
MAX_TICKS = 3342                        # ticks per second: 15 rad/s
DELAY = 0.10                            # s: how slowly a wheel follows its command


def to_16_bits(n):
    return (n + 32768) % 65536 - 32768


class Board:
    """The board, its two motors, and the real position of the robot on the floor."""

    def __init__(self):
        self.target = [0.0, 0.0]        # rad/s of the motors, as commanded
        self.speed = [0.0, 0.0]         # rad/s of the WHEELS: positive drives the robot forward
        self.angle = [0.0, 0.0]         # rad of the wheels
        self.x = self.y = self.theta = 0.0
        self.volts = 11.84
        self.bad_lines = 0
        self.buffer = b''

    def receive(self, data):
        self.buffer += data
        *lines, self.buffer = self.buffer.split(b'\n')
        for line in lines:
            try:
                name, left, right = line.decode().split()
                left, right = int(left), int(right)
            except ValueError:
                self.bad_lines += 1
                continue
            if name != 'V' or max(abs(left), abs(right)) > MAX_TICKS:
                self.bad_lines += 1     # the board ignores the line
                continue
            self.target = [left * 2 * math.pi / TICKS_PER_TURN, right * 2 * math.pi / TICKS_PER_TURN]

    def step(self, dt):
        wheels = self.target[0], -self.target[1]        # the right motor is a mirror of the left one
        for i in (0, 1):
            self.speed[i] += (wheels[i] - self.speed[i]) * min(1.0, dt / DELAY)
            self.angle[i] += self.speed[i] * dt
        v = RADIUS * (self.speed[0] + self.speed[1]) / 2.0
        w = RADIUS * (self.speed[1] - self.speed[0]) / DISTANCE
        self.x += v * math.cos(self.theta + w * dt / 2.0) * dt
        self.y += v * math.sin(self.theta + w * dt / 2.0) * dt
        self.theta += w * dt

    def answer(self, ms):
        ticks = [math.floor(a / (2 * math.pi) * TICKS_PER_TURN) for a in self.angle]
        left, right = to_16_bits(32100 + ticks[0]), to_16_bits(-31950 - ticks[1])
        return f'S {ms} {left} {right} {round(self.volts * 1000)}\n'.encode()


class BoardThread(threading.Thread):
    """Run a Board in real time on a virtual serial port."""

    def __init__(self, port=PORT):
        super().__init__(daemon=True)
        self.board, self.port, self.running = Board(), port, True
        self.ours, theirs = pty.openpty()
        tty.setraw(theirs)
        os.set_blocking(self.ours, False)
        if os.path.islink(port):
            os.remove(port)
        os.symlink(os.ttyname(theirs), port)

    def run(self):
        start = last = time.monotonic()
        next_answer, count = 0.0, 0
        while self.running:
            time.sleep(0.002)
            now = time.monotonic()
            try:
                self.board.receive(os.read(self.ours, 1024))
            except BlockingIOError:
                pass                    # nothing to read now
            self.board.step(now - last)
            last = now
            t = now - start
            if t >= next_answer:        # 20 answers per second
                next_answer, count = t + 0.05, count + 1
                line = self.board.answer(int(t * 1000))
                try:                    # sometimes a line is damaged, as on a real cable
                    os.write(self.ours, line[:7] + b'\n' if count % 40 == 0 else line)
                except BlockingIOError:
                    pass                # nobody reads the answers

    def close(self):
        self.running = False
        self.join()
        if os.path.islink(self.port):
            os.remove(self.port)


def main():
    thread = BoardThread()
    thread.start()
    print(f'simulated board on {PORT}: Ctrl-C to stop', flush=True)
    try:
        while True:
            time.sleep(1.0)
            b = thread.board
            print(f'wheels {b.speed[0]:6.2f} {b.speed[1]:6.2f} rad/s   robot x {b.x:6.3f}  y {b.y:6.3f} m'
                  f'  direction {math.degrees(b.theta):6.1f} deg   ignored lines {b.bad_lines}', flush=True)
    except KeyboardInterrupt:
        pass
    thread.close()


if __name__ == '__main__':
    main()
