# ros2_robotics_course — ros2_basics_py/rectangle_area.py
# The pure logic of the RectangleArea service (lesson 9g, do it yourself),
# kept apart from ROS so that it can be unit-tested.
# Copyright (c) 2026 Anis Koubaa. Licensed CC BY-NC-SA 4.0.


def rectangle_area(width, length):
    """Return width * length, or raise ValueError if a side is negative."""
    if width < 0.0 or length < 0.0:
        raise ValueError('sides must be >= 0, got %r and %r' % (width, length))
    return width * length
