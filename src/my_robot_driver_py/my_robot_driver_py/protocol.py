# ros2_robotics_course — my_robot_driver_py/protocol.py
# The language of the motor board: text lines on the serial port.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
# No ROS in this file, so it can be tested without a robot. Read the data sheet of the board first:
# labs/c2_project2_robot_driver.md


def encode_command(left, right):
    """The two motor speeds (whole numbers, ticks per second) -> the bytes for the board."""
    # TODO 1: the line of the data sheet, for example b'V 1671 -1671\n'
    return b''                          # placeholder


def decode_answer(line):
    """One line of the board -> (ms, left_counter, right_counter, volts), or None if it is damaged."""
    # TODO 2: 'S 5230 32100 -31950 11840' -> (5230, 32100, -31950, 11.84)
    #         A damaged line ('S 52', 'S 5230 3x 7 11840', '') -> None. It must never stop the driver.
    return None                         # placeholder
