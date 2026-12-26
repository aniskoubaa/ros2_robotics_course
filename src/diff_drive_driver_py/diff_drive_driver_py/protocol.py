# ros2_robotics_course — diff_drive_driver_py/protocol.py
# The text lines between the ROS driver and the motor board.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.
#
#   computer -> board   "M 10.00\n"          wheel speed in rad/s (one number per motor)
#   board -> computer   "E 5230 132\n"       board time in ms, then the ticks of each encoder
#
# No ROS in this file, so it can be tested with plain pytest.


def encode_speeds(*speeds):
    """Wheel speeds (rad/s) -> the bytes of one command line."""
    text = 'M ' + ' '.join(f'{s:.2f}' for s in speeds) + '\n'
    return text.encode()


def decode_speeds(line):
    """One command line -> a list of wheel speeds, or None when the line is damaged."""
    words = line.split()
    if len(words) < 2 or words[0] != 'M':
        return None
    try:
        return [float(w) for w in words[1:]]
    except ValueError:
        return None


def encode_ticks(ms, ticks):
    """Board time (ms) and encoder ticks -> the bytes of one answer line."""
    text = f'E {ms} ' + ' '.join(str(n) for n in ticks) + '\n'
    return text.encode()


def decode_ticks(line):
    """One answer line -> (time in ms, list of ticks), or None when the line is damaged."""
    words = line.split()
    if len(words) < 3 or words[0] != 'E':
        return None
    try:
        numbers = [int(w) for w in words[1:]]
    except ValueError:
        return None
    return numbers[0], numbers[1:]
