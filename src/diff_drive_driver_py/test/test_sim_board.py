# ros2_robotics_course — test/test_sim_board.py
# The simulated board: it reaches its speed, stops without messages, and feels its battery.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
from diff_drive_driver_py.sim_board import Board
import pytest


def run(board, seconds, line=None, dt=0.005):
    for _ in range(round(seconds / dt)):
        if line:
            board.receive(line)
        board.step(dt)


def test_reaches_the_speed_and_counts():
    board = Board()
    run(board, 2.0, b'M 10.00\n')
    assert board.duty[0] == pytest.approx(0.5)
    assert board.speed[0] == pytest.approx(10.0, abs=0.01)
    assert board.ticks()[0] > 0


def test_stops_without_messages():
    board = Board()
    run(board, 2.0, b'M 10.00\n')
    run(board, 0.4)
    assert board.speed[0] == pytest.approx(10.0, abs=0.01)   # still inside the time limit
    run(board, 1.5)
    assert board.speed[0] == pytest.approx(0.0, abs=0.01)


def test_weak_battery_is_slower():
    board = Board(battery=10.0)
    run(board, 2.0, b'M 10.00\n')
    assert board.speed[0] == pytest.approx(8.33, abs=0.01)


def test_a_line_in_two_pieces():
    board = Board(motors=2)
    board.receive(b'M 1.00 ')
    assert board.target == [0.0, 0.0]
    board.receive(b'2.00\n')
    assert board.target == [1.0, 2.0]


def test_wrong_number_of_motors_is_ignored():
    board = Board(motors=2)
    board.receive(b'M 5.00\n')
    assert board.target == [0.0, 0.0]


def test_pid_keeps_the_speed_with_a_weak_battery():
    board = Board(battery=10.0, pid=True)
    run(board, 3.0, b'M 10.00\n')
    assert board.speed[0] == pytest.approx(10.0, abs=0.2)
    assert board.duty[0] == pytest.approx(0.6, abs=0.02)
    run(board, 3.0, b'M -5.00\n')
    assert board.speed[0] == pytest.approx(-5.0, abs=0.2)
    run(board, 2.0)
    assert board.speed[0] == pytest.approx(0.0, abs=0.01)


def test_pid_cannot_give_more_than_the_battery():
    board = Board(battery=10.0, pid=True)
    run(board, 10.0, b'M 20.00\n')
    assert board.duty[0] == 1.0
    assert board.speed[0] == pytest.approx(16.67, abs=0.02)
    run(board, 1.5, b'M 10.00\n')                     # the sum did not grow: a fast return
    assert board.speed[0] == pytest.approx(10.0, abs=0.2)
